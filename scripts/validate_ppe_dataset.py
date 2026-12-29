#!/usr/bin/env python3
"""Read-only validator for the Construction Site Safety v29 YOLO dataset.

Checks: data.yaml paths/classes, image-label pairing, YOLO label format,
class-id range, bbox bounds, empty labels, corrupt images, duplicate hashes,
cross-split source-base leakage, and class imbalance.

No files are modified. No training is performed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
RF_BASE_RE = re.compile(r"_jpg\.rf\.[0-9a-f]{32}$", re.IGNORECASE)


def parse_simple_yaml(text: str) -> dict:
    """Minimal YAML parser for this dataset's simple key/value structure."""
    data = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if not key:
            continue
        # list like ['a', 'b']
        if val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            items = []
            for part in inner.split(","):
                p = part.strip().strip("'\"")
                if p:
                    items.append(p)
            data[key] = items
        elif val.lower() in {"true", "false"}:
            data[key] = val.lower() == "true"
        elif re.fullmatch(r"-?\d+", val):
            data[key] = int(val)
        elif (val.startswith("'") and val.endswith("'")) or (val.startswith('"') and val.endswith('"')):
            data[key] = val[1:-1]
        elif val == "":
            data[key] = None
        else:
            data[key] = val
    return data


def load_yaml(path: Path) -> dict:
    try:
        import yaml  # type: ignore
        with path.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except Exception:
        return parse_simple_yaml(path.read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def source_base(stem: str) -> str:
    # Strip Roboflow augmentation suffix to recover source identity.
    m = RF_BASE_RE.search(stem)
    if m:
        return stem[: m.start()]
    return stem


def verify_images(paths, check_pixels: bool):
    corrupt = []
    dims = Counter()
    formats = Counter()
    try:
        from PIL import Image  # type: ignore
    except Exception as e:
        return corrupt, dims, formats, f"PIL unavailable: {e}"
    for p in paths:
        try:
            with Image.open(p) as img:
                formats[img.format or "unknown"] += 1
                dims[img.size] += 1
                if check_pixels:
                    img.load()
                else:
                    img.verify()
        except Exception as e:
            corrupt.append((str(p), str(e)))
    return corrupt, dims, formats, None


def scan_split(split_name: str, images_dir: Path, labels_dir: Path, nc: int, check_pixels: bool):
    result = {
        "split": split_name,
        "images_dir": str(images_dir),
        "labels_dir": str(labels_dir),
        "exists_images_dir": images_dir.exists(),
        "exists_labels_dir": labels_dir.exists(),
        "image_count": 0,
        "label_count": 0,
        "unmatched_images": [],
        "unmatched_labels": [],
        "empty_label_files": [],
        "bad_label_lines": [],
        "out_of_range_class_ids": [],
        "out_of_bounds_boxes": [],
        "zero_or_negative_boxes": [],
        "boxes_per_class": Counter(),
        "total_boxes": 0,
        "duplicate_hashes_within_split": {},
        "corrupt_images": [],
        "image_formats": {},
        "image_dimensions": {},
        "source_bases": Counter(),
    }
    if not images_dir.exists() or not labels_dir.exists():
        return result

    images = {p.stem: p for p in images_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS}
    labels = {p.stem: p for p in labels_dir.iterdir() if p.is_file() and p.suffix.lower() == ".txt"}
    result["image_count"] = len(images)
    result["label_count"] = len(labels)

    img_only = sorted(set(images) - set(labels))
    lbl_only = sorted(set(labels) - set(images))
    result["unmatched_images"] = img_only[:20]
    result["unmatched_images_count"] = len(img_only)
    result["unmatched_labels"] = lbl_only[:20]
    result["unmatched_labels_count"] = len(lbl_only)

    for stem, lp in labels.items():
        text = lp.read_text(encoding="utf-8", errors="replace").strip()
        if not text:
            result["empty_label_files"].append(lp.name)
            continue
        for ln, line in enumerate(text.splitlines(), start=1):
            parts = line.strip().split()
            if len(parts) != 5:
                result["bad_label_lines"].append(f"{lp.name}:{ln}: expected 5 fields got {len(parts)}")
                continue
            try:
                cls = int(float(parts[0]))
                x, y, w, h = map(float, parts[1:])
            except Exception as e:
                result["bad_label_lines"].append(f"{lp.name}:{ln}: parse error {e}")
                continue
            if cls < 0 or cls >= nc:
                result["out_of_range_class_ids"].append(f"{lp.name}:{ln}: class {cls}")
                continue
            result["boxes_per_class"][cls] += 1
            result["total_boxes"] += 1
            if w <= 0 or h <= 0:
                result["zero_or_negative_boxes"].append(f"{lp.name}:{ln}: w={w} h={h}")
            # YOLO normalized cx,cy,w,h
            if min(x, y, w, h) < 0 or max(x, y, w, h) > 1.000001:
                result["out_of_bounds_boxes"].append(f"{lp.name}:{ln}: {x},{y},{w},{h}")
            # also check box edges
            x1, y1, x2, y2 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
            if min(x1, y1) < -0.000001 or max(x2, y2) > 1.000001:
                result["out_of_bounds_boxes"].append(f"{lp.name}:{ln}: edge overflow {x1},{y1},{x2},{y2}")

    # image integrity + hashes
    hashes = defaultdict(list)
    for stem, ip in images.items():
        h = sha256_file(ip)
        hashes[h].append(ip.name)
        result["source_bases"][source_base(stem)] += 1
    result["duplicate_hashes_within_split"] = {h: v for h, v in hashes.items() if len(v) > 1}

    corrupt, dims, formats, pil_err = verify_images(list(images.values()), check_pixels=check_pixels)
    result["corrupt_images"] = corrupt[:20]
    result["corrupt_images_count"] = len(corrupt)
    result["image_formats"] = dict(formats)
    result["image_dimensions"] = {f"{k[0]}x{k[1]}": v for k, v in dims.most_common()}
    result["pil_check_error"] = pil_err
    return result


def main():
    ap = argparse.ArgumentParser(description="Validate a YOLO PPE dataset (read-only).")
    ap.add_argument("--data", default="datasets/Construction-Site-Safety-v29/data.yaml", help="Path to data.yaml")
    ap.add_argument("--check-pixels", action="store_true", help="Fully decode images (slower) instead of verify()")
    ap.add_argument("--json-out", default=None, help="Optional JSON report output path")
    args = ap.parse_args()

    data_path = Path(args.data).resolve()
    report = {"data_yaml": str(data_path), "exists": data_path.exists(), "errors": [], "warnings": []}
    if not data_path.exists():
        report["errors"].append(f"data.yaml not found: {data_path}")
        print(json.dumps(report, indent=2))
        return 2

    cfg = load_yaml(data_path)
    report["config"] = cfg
    base = data_path.parent
    root = (base / str(cfg.get("path", "."))).resolve()
    report["resolved_root"] = str(root)

    names = cfg.get("names")
    nc = cfg.get("nc")
    if isinstance(names, dict):
        # YOLO sometimes uses dict
        names_list = [names[k] for k in sorted(names.keys(), key=lambda x: int(x))]
    else:
        names_list = list(names) if names else []
    report["class_names"] = names_list
    report["nc"] = nc
    if nc != len(names_list):
        report["errors"].append(f"nc ({nc}) != len(names) ({len(names_list)})")
    if len(set(names_list)) != len(names_list):
        report["errors"].append("Duplicate class names detected")
    # check common naming issues
    for i, n in enumerate(names_list):
        if n != n.strip():
            report["warnings"].append(f"class {i} has surrounding whitespace: {n!r}")

    splits = {}
    split_keys = [("train", cfg.get("train")), ("val", cfg.get("val")), ("test", cfg.get("test"))]
    for split_name, rel in split_keys:
        if rel is None:
            report["warnings"].append(f"split '{split_name}' missing from yaml")
            continue
        img_dir = (root / str(rel)).resolve()
        # infer labels dir
        parts = list(img_dir.parts)
        if "images" in parts:
            idx = len(parts) - 1 - parts[::-1].index("images")
            lbl_parts = parts.copy()
            lbl_parts[idx] = "labels"
            lbl_dir = Path(*lbl_parts)
        else:
            lbl_dir = img_dir.parent / "labels"
        report[f"{split_name}_path_resolves"] = img_dir.exists()
        report[f"{split_name}_images_dir"] = str(img_dir)
        report[f"{split_name}_labels_dir"] = str(lbl_dir)
        if not img_dir.exists():
            report["errors"].append(f"{split_name} images dir missing: {img_dir}")
        if not lbl_dir.exists():
            report["errors"].append(f"{split_name} labels dir missing: {lbl_dir}")
        splits[split_name] = scan_split(split_name, img_dir, lbl_dir, nc if isinstance(nc, int) else len(names_list), args.check_pixels)

    # Cross-split exact-hash duplicates
    hash_locations = defaultdict(list)
    for sname, s in splits.items():
        # rebuild hash map (we didn't store full map except duplicates) - rescan cheaply by reading names? 
        pass
    # recompute full hash index
    full_hashes = defaultdict(list)
    for sname, rel in split_keys:
        if rel is None or sname not in splits: continue
        img_dir = Path(splits[sname]["images_dir"])
        if not img_dir.exists(): continue
        for p in img_dir.iterdir():
            if p.is_file() and p.suffix.lower() in IMAGE_EXTS:
                full_hashes[sha256_file(p)].append(f"{sname}/images/{p.name}")
    report["cross_split_exact_duplicate_images"] = {h: v for h, v in full_hashes.items() if len({x.split('/')[0] for x in v}) > 1}

    # Cross-split source-base leakage
    base_locations = defaultdict(list)
    for sname, s in splits.items():
        for base_name, count in s["source_bases"].items():
            base_locations[base_name].append((sname, count))
    leakage = {b: locs for b, locs in base_locations.items() if len({s for s,_ in locs}) > 1}
    report["cross_split_source_base_leakage"] = leakage

    # Class balance
    totals = Counter()
    per_split = {}
    for sname, s in splits.items():
        c = {int(k): int(v) for k, v in s["boxes_per_class"].items()}
        per_split[sname] = c
        totals.update(c)
    report["boxes_per_class_per_split"] = per_split
    report["boxes_per_class_total"] = {int(k): int(v) for k, v in sorted(totals.items())}
    if totals:
        mx = max(totals.values()); mn = min(totals.values())
        report["class_imbalance_ratio_max_min"] = round(mx / mn, 4) if mn else None
        report["most_frequent_class"] = {"id": max(totals, key=totals.get), "name": names_list[max(totals, key=totals.get)] if max(totals, key=totals.get) < len(names_list) else None, "boxes": int(mx)}
        report["least_frequent_class"] = {"id": min(totals, key=totals.get), "name": names_list[min(totals, key=totals.get)] if min(totals, key=totals.get) < len(names_list) else None, "boxes": int(mn)}

    # Summaries per split (compact)
    compact = {}
    for sname, s in splits.items():
        compact[sname] = {
            "image_count": s["image_count"],
            "label_count": s["label_count"],
            "unmatched_images_count": s.get("unmatched_images_count", 0),
            "unmatched_labels_count": s.get("unmatched_labels_count", 0),
            "empty_label_files": len(s["empty_label_files"]),
            "bad_label_lines": len(s["bad_label_lines"]),
            "out_of_range_class_ids": len(s["out_of_range_class_ids"]),
            "out_of_bounds_boxes": len(s["out_of_bounds_boxes"]),
            "zero_or_negative_boxes": len(s["zero_or_negative_boxes"]),
            "total_boxes": s["total_boxes"],
            "corrupt_images_count": s.get("corrupt_images_count", 0),
            "duplicate_hashes_within_split": len(s["duplicate_hashes_within_split"]),
            "image_dimensions": s["image_dimensions"],
            "image_formats": s["image_formats"],
            "pil_check_error": s["pil_check_error"],
            "empty_label_examples": s["empty_label_files"][:10],
        }
    report["split_summary"] = compact

    # Overall verdict
    hard_errors = list(report["errors"])
    for sname, s in compact.items():
        if s["unmatched_images_count"] or s["unmatched_labels_count"]:
            hard_errors.append(f"{sname}: unmatched image/label pairs")
        if s["bad_label_lines"]:
            hard_errors.append(f"{sname}: bad label lines")
        if s["out_of_range_class_ids"]:
            hard_errors.append(f"{sname}: out-of-range class IDs")
        if s["out_of_bounds_boxes"]:
            hard_errors.append(f"{sname}: out-of-bounds boxes")
        if s["zero_or_negative_boxes"]:
            hard_errors.append(f"{sname}: zero/negative boxes")
        if s["corrupt_images_count"]:
            hard_errors.append(f"{sname}: corrupt images")
        if s["duplicate_hashes_within_split"]:
            hard_errors.append(f"{sname}: duplicate image hashes within split")
    if report["cross_split_exact_duplicate_images"]:
        hard_errors.append("cross-split exact duplicate images found")
    if report["cross_split_source_base_leakage"]:
        hard_errors.append("cross-split source-base leakage found")
    report["hard_errors"] = hard_errors
    report["PASS"] = len(hard_errors) == 0

    if args.json_out:
        out = Path(args.json_out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"JSON report written: {out}")

    # Human-readable summary
    print("=== PPE DATASET VALIDATION ===")
    print(f"data.yaml: {data_path}")
    print(f"root: {root}")
    print(f"nc: {nc}  names: {names_list}")
    print(f"paths resolve: train={report.get('train_path_resolves')} valid={report.get('val_path_resolves')} test={report.get('test_path_resolves')}")
    for sname, s in compact.items():
        print(f"[{sname}] images={s['image_count']} labels={s['label_count']} boxes={s['total_boxes']} empty_labels={s['empty_label_files']} unmatched_img={s['unmatched_images_count']} unmatched_lbl={s['unmatched_labels_count']} bad_lines={s['bad_label_lines']} oob={s['out_of_bounds_boxes']} zero={s['zero_or_negative_boxes']} corrupt={s['corrupt_images_count']} dup_hashes={s['duplicate_hashes_within_split']}")
        print(f"        dims={s['image_dimensions']} formats={s['image_formats']}")
    print(f"cross_split_exact_duplicate_images: {len(report['cross_split_exact_duplicate_images'])}")
    print(f"cross_split_source_base_leakage: {len(report['cross_split_source_base_leakage'])}")
    if leakage:
        for b, locs in leakage.items():
            print(f"  leakage: {b} -> {locs}")
    print(f"class_imbalance_ratio_max_min: {report.get('class_imbalance_ratio_max_min')}")
    print(f"most_frequent: {report.get('most_frequent_class')}")
    print(f"least_frequent: {report.get('least_frequent_class')}")
    print(f"boxes_per_class_total: {report.get('boxes_per_class_total')}")
    if report["warnings"]:
        print("WARNINGS:")
        for w in report["warnings"]: print(f" - {w}")
    if hard_errors:
        print("HARD ERRORS:")
        for e in hard_errors: print(f" - {e}")
    print(f"RESULT: {'PASS' if report['PASS'] else 'FAIL'}")
    return 0 if report["PASS"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
