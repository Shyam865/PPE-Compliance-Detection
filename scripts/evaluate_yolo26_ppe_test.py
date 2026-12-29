#!/usr/bin/env python3
"""Final held-out TEST evaluation for the trained YOLO26 PPE model.

Run ONLY after training/hyperparameter tuning is finalized. Requires the
--confirm-finalized flag as an explicit safeguard. Never used during training.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DEFAULT_DATA = PROJECT / "datasets" / "Construction-Site-Safety-v29" / "data.yaml"


def main() -> int:
    ap = argparse.ArgumentParser(description="Evaluate final best.pt on held-out test split only.")
    ap.add_argument("--weights", type=Path, required=True, help="Path to final best.pt")
    ap.add_argument("--data", type=Path, default=DEFAULT_DATA)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--name", default="ppe_yolo26n_v29_test")
    ap.add_argument("--confirm-finalized", action="store_true",
                    help="Explicit confirmation that training/tuning is finalized")
    args = ap.parse_args()

    if not args.confirm_finalized:
        raise SystemExit("STOP: pass --confirm-finalized to run held-out test evaluation.")
    weights = args.weights.resolve()
    data_path = args.data.resolve()
    if not weights.exists():
        raise SystemExit(f"STOP: weights not found: {weights}")
    if not data_path.exists():
        raise SystemExit(f"STOP: data.yaml not found: {data_path}")

    from ultralytics import YOLO
    import ultralytics

    print(f"[test] weights={weights} data={data_path} split=test (ONLY)")
    model = YOLO(str(weights))
    metrics = model.val(
        data=str(data_path),
        split="test",
        imgsz=args.imgsz,
        batch=args.batch,
        device="cpu",
        workers=args.workers,
        plots=True,
        save_json=True,
        project=str(PROJECT / "runs" / "detect"),
        name=args.name,
    )
    run_dir = PROJECT / "runs" / "detect" / args.name
    summary = {
        "weights": str(weights),
        "data_yaml": str(data_path),
        "split": "test",
        "ultralytics_version": ultralytics.__version__,
        "results_dir": str(run_dir),
        "metrics": {
            "precision": getattr(metrics, "results_dict", {}).get("metrics/precision(B)"),
            "recall": getattr(metrics, "results_dict", {}).get("metrics/recall(B)"),
            "mAP50": getattr(metrics, "results_dict", {}).get("metrics/mAP50(B)"),
            "mAP50_95": getattr(metrics, "results_dict", {}).get("metrics/mAP50-95(B)"),
        },
    }
    out = run_dir / "test_evaluation_summary.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[test] summary written: {out}")
    print(f"[test] metrics: {summary['metrics']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
