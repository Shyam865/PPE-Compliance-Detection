#!/usr/bin/env python3
"""YOLO26 PPE training pipeline (cleaned v29 dataset only).

Loads the existing cleaned data.yaml, trains with the train split and validates
on the validation split every epoch. The test split is NEVER accessed here;
use scripts/evaluate_yolo26_ppe_test.py only after training is finalized.

Read-only with respect to the dataset. Saves all logs, metrics, plots and weights
under runs/detect/<run-name>.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import threading
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DEFAULT_DATA = PROJECT / "datasets" / "Construction-Site-Safety-v29" / "data.yaml"
DEFAULT_WEIGHTS = "yolo26n.pt"


def parse_simple_yaml(text: str) -> dict:
    """Fallback parser for simple key/value YAML if PyYAML is unavailable."""
    cfg = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip(), v.strip()
        if not k or v == "":
            continue
        if v.startswith("[") and v.endswith("]"):
            cfg[k] = [p.strip().strip("'\"") for p in v[1:-1].split(",") if p.strip()]
        elif v.isdigit():
            cfg[k] = int(v)
        elif (v.startswith("'") and v.endswith("'")) or (v.startswith('"') and v.endswith('"')):
            cfg[k] = v[1:-1]
        else:
            cfg[k] = v
    return cfg


def load_yaml(path: Path) -> dict:
    try:
        import yaml  # type: ignore
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception:
        return parse_simple_yaml(path.read_text(encoding="utf-8"))


class ResourceMonitor:
    """Samples process RSS (including children) while training runs."""

    def __init__(self, interval: float = 2.0, min_available_mb: int = 700):
        self.interval = interval
        self.min_available_mb = min_available_mb
        self.samples_mb: list[float] = []
        self.avail_mb_samples: list[float] = []
        self.temp_c_samples: list[float] = []
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.stop_reason: str | None = None
        self._temp_tick = 0

    def _rss_mb(self) -> float | None:
        try:
            import psutil  # type: ignore
            p = psutil.Process(os.getpid())
            procs = [p] + p.children(recursive=True)
            return sum(pr.memory_info().rss for pr in procs if pr.is_running()) / (1024 * 1024)
        except Exception:
            return None

    def _read_temp_c(self) -> float | None:
        # Windows thermal zone counter is decikelvin in this environment.
        try:
            import subprocess
            r = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "Get-CimInstance Win32_PerfFormattedData_Counters_ThermalZoneInformation | Select-Object -ExpandProperty Temperature"],
                capture_output=True, text=True, timeout=10,
            )
            vals = [float(x.strip()) for x in r.stdout.splitlines() if x.strip()]
            if vals:
                v = max(vals)
                return round(v - 273.15, 1) if v > 200 else round(v, 1)
        except Exception:
            return None
        return None

    def _loop(self) -> None:
        while not self._stop.is_set():
            val = self._rss_mb()
            if val is not None:
                self.samples_mb.append(val)
            try:
                import psutil  # type: ignore
                avail_mb = psutil.virtual_memory().available / (1024 * 1024)
                self.avail_mb_samples.append(avail_mb)
                if avail_mb < self.min_available_mb:
                    self.stop_reason = f"LOW_AVAILABLE_RAM ({avail_mb:.0f} MB < {self.min_available_mb} MB)"
                    print(f"[safety] {self.stop_reason}; terminating to protect system stability.")
                    os._exit(2)
            except Exception:
                pass
            if self._temp_tick % 5 == 0:
                t = self._read_temp_c()
                if t is not None:
                    self.temp_c_samples.append(t)
            self._temp_tick += 1
            self._stop.wait(self.interval)

    def __enter__(self):
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *args):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=5)
        val = self._rss_mb()
        if val is not None:
            self.samples_mb.append(val)

    def summary(self) -> dict:
        out = {"available": bool(self.samples_mb), "safety_stop": self.stop_reason}
        if self.samples_mb:
            out.update({
                "samples": len(self.samples_mb),
                "peak_rss_mb": round(max(self.samples_mb), 1),
                "avg_rss_mb": round(sum(self.samples_mb) / len(self.samples_mb), 1),
                "min_rss_mb": round(min(self.samples_mb), 1),
                "last_rss_mb": round(self.samples_mb[-1], 1),
            })
        if self.avail_mb_samples:
            out.update({
                "min_available_mb": round(min(self.avail_mb_samples), 1),
                "last_available_mb": round(self.avail_mb_samples[-1], 1),
            })
        if self.temp_c_samples:
            out.update({
                "temp_samples": len(self.temp_c_samples),
                "peak_temp_c": round(max(self.temp_c_samples), 1),
                "avg_temp_c": round(sum(self.temp_c_samples) / len(self.temp_c_samples), 1),
                "last_temp_c": round(self.temp_c_samples[-1], 1),
            })
        else:
            out["temp_c"] = "unavailable"
        return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Train YOLO26 on cleaned PPE v29 (train+val only).")
    ap.add_argument("--data", type=Path, default=DEFAULT_DATA)
    ap.add_argument("--model", default=DEFAULT_WEIGHTS)
    ap.add_argument("--epochs", type=int, default=5)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--patience", type=int, default=15)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--name", default=None, help="Run folder name under runs/detect/")
    ap.add_argument("--resume", action="store_true", help="Resume an interrupted run (same --name)")
    ap.add_argument("--resume-from", type=Path, default=None,
                    help="Exact checkpoint (last.pt) to resume from; avoids get_latest_run() ambiguity")
    args = ap.parse_args()

    data_path = args.data.resolve()
    if not data_path.exists():
        raise SystemExit(f"STOP: data.yaml not found: {data_path}")
    cfg = load_yaml(data_path)
    root = (data_path.parent / str(cfg.get("path", "."))).resolve()

    train_dir = (root / str(cfg["train"])).resolve()
    val_dir = (root / str(cfg["val"])).resolve()
    for label, d in [("train", train_dir), ("val", val_dir)]:
        if not d.exists():
            raise SystemExit(f"STOP: {label} split missing: {d}")
    train_count = len([p for p in train_dir.iterdir() if p.is_file()])
    val_count = len([p for p in val_dir.iterdir() if p.is_file()])

    # Guard: prove test split exists in YAML but is never used by this script.
    test_dir = (root / str(cfg["test"])).resolve() if cfg.get("test") else None
    test_count = len([p for p in test_dir.iterdir() if p.is_file()]) if test_dir and test_dir.exists() else None
    print(f"[setup] data.yaml: {data_path}")
    print(f"[setup] nc={cfg.get('nc')} names={cfg.get('names')}")
    print(f"[setup] train={train_dir} ({train_count} images)")
    print(f"[setup] val={val_dir} ({val_count} images)")
    print(f"[setup] test={test_dir} ({test_count} images) -- NOT USED during training")

    from ultralytics import YOLO
    import ultralytics
    import torch

    print(f"[setup] ultralytics={ultralytics.__version__} torch={torch.__version__} cuda={torch.cuda.is_available()}")
    model = YOLO(args.model)
    print(f"[setup] loaded model: {args.model} (task={model.task})")

    run_name = args.name or ("ppe_yolo26n_v29_smoke" if args.epochs <= 5 else "ppe_yolo26n_v29")
    resume_val = str(args.resume_from.resolve()) if args.resume_from else args.resume
    resuming = bool(resume_val)
    t0 = time.perf_counter()
    with ResourceMonitor() as mon:
        results = model.train(
            data=str(data_path),
            epochs=args.epochs,
            imgsz=args.imgsz,
            batch=args.batch,
            device="cpu",
            workers=args.workers,
            amp=False,
            patience=args.patience,
            seed=args.seed,
            plots=True,
            save=True,
            exist_ok=resuming,
            resume=resume_val,
            project=str(PROJECT / "runs" / "detect"),
            name=run_name,
            verbose=True,
        )
    elapsed = time.perf_counter() - t0
    run_dir = PROJECT / "runs" / "detect" / run_name
    metrics_csv = run_dir / "results.csv"

    rows = []
    if metrics_csv.exists():
        with metrics_csv.open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    numeric_cols = [
        "train/box_loss", "train/cls_loss", "train/l1_loss",
        "metrics/precision(B)", "metrics/recall(B)", "metrics/mAP50(B)", "metrics/mAP50-95(B)",
        "val/box_loss", "val/cls_loss", "val/l1_loss", "time",
    ]
    clean_rows = []
    for r in rows:
        d = {}
        for k, v in r.items():
            k = k.strip()
            try:
                d[k] = float(v)
            except (TypeError, ValueError):
                d[k] = v
        clean_rows.append(d)

    per_epoch_s = [float(r["time"]) for r in clean_rows if isinstance(r.get("time"), float)]
    summary = {
        "run_dir": str(run_dir),
        "data_yaml": str(data_path),
        "model": args.model,
        "ultralytics_version": ultralytics.__version__,
        "torch_version": torch.__version__,
        "config": {
            "epochs": args.epochs, "imgsz": args.imgsz, "batch": args.batch,
            "device": "cpu", "workers": args.workers, "amp": False,
            "patience": args.patience, "seed": args.seed,
        },
        "split_counts": {"train": train_count, "val": val_count, "test_not_used": test_count},
        "total_wall_seconds": round(elapsed, 1),
        "mean_epoch_seconds": round(sum(per_epoch_s) / len(per_epoch_s), 1) if per_epoch_s else None,
        "per_epoch_seconds": per_epoch_s,
        "resource_usage": mon.summary(),
        "epochs": clean_rows,
        "final_metrics": clean_rows[-1] if clean_rows else {},
    }
    summary_path = run_dir / "training_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\n[done] wall={elapsed:.1f}s mean_epoch={summary['mean_epoch_seconds']}s")
    print(f"[done] resources={summary['resource_usage']}")
    if clean_rows:
        last = clean_rows[-1]
        print("[done] final:", {k: last.get(k) for k in numeric_cols if k in last})
    print(f"[done] outputs in {run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
