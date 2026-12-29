# YOLO26 Training Environment Setup (Verified)

## Python / OS
- Python 3.14.6 (Windows amd64, `py -` launcher)
- OS host CPU: AMD Ryzen 5 7520U with Radeon Graphics (4C/8T), no CUDA / no NVIDIA GPU
- Project-local virtual environment only: `.venv/` (global Python untouched)

## Official compatible CPU-only dependency pair
Verified against `https://pytorch.org/get-started/previous-versions/` (v2.14.1 CPU wheel command) and the official CPU wheel index `https://download.pytorch.org/whl/cpu/torch/` + `/torchvision/`:

| Package | Version | Wheel |
| --- | --- | --- |
| torch | `2.14.1+cpu` | `torch-2.14.1+cpu-cp314-cp314-win_amd64.whl` (125,949,396 B) |
| torchvision | `0.29.1+cpu` | `torchvision-0.29.1+cpu-cp314-cp314-win_amd64.whl` (1,376,914 B) |
| ultralytics | `8.4.254` | `ultralytics-8.4.254-py3-none-any.whl` |
| opencv-python | `5.1.0.95` | `opencv_python-5.1.0.95-cp37-abi3-win_amd64.whl` |
| numpy | `2.5.5` | cp314 wheel |
| matplotlib / pandas / scipy / psutil / pyyaml / seaborn / tqdm | 3.11.2 / 3.1.2 / 1.18.1 / 7.2.2 / 6.0.5 / 0.13.2 / 4.70.2 | resolved via pip `--dry-run --report`, all SHA-256 verified |

Note: large wheel downloads from `files.pythonhosted.org` and `download.pytorch.org` intermittently reset (`WinError 10054`); all wheels were downloaded with resumable `curl` and verified against PyPI SHA-256 hashes before offline installation into `.venv`. No version was silently changed.

## Import / model / dataset verification
```
torch 2.14.1+cpu cuda False
torchvision 0.29.1+cpu
ultralytics 8.4.254
cv2 5.1.0 numpy 2.5.5 matplotlib 3.11.2 pandas 3.1.2 psutil 7.2.2
MODEL OK detect 2572280 params   (yolo26n.pt)
DATA OK nc=10 names=['Hardhat','Mask','NO-Hardhat','NO-Mask','NO-Safety Vest','Person','Safety Cone','Safety Vest','machinery','vehicle']
{'train': True, 'val': True, 'test': True}
```

`yolo26n.pt`: 5,544,453 B, SHA-256 `9B09CC8BF347F0FC8A5F7657480587F25DB09B34BF33B0652110FB03A8AD4FEF` (official Ultralytics release).

## Scripts
- `scripts/train_yolo26_ppe.py`: train + valid only; never reads the test split; saves `results.csv`, plots, `best.pt`/`last.pt`, and `training_summary.json` (wall time, mean epoch time, RSS peak/avg via psutil).
- `scripts/evaluate_yolo26_ppe_test.py`: held-out test evaluation only; requires explicit `--confirm-finalized`; to be run only after training is finalized.

## Data YAML path fix
Ultralytics 8.4.254 `check_det_dataset` resolved `path: .` relative to the current working directory (project root) instead of the YAML's folder, so `valid/images` was not found. Removed the `path:` line from `datasets/Construction-Site-Safety-v29/data.yaml` so Ultralytics uses `Path(yaml_file).parent` as the dataset root; `check_det_dataset` and `validate_ppe_dataset.py` both resolve `train`/`val`/`test` correctly and validation remains PASS.

## Smoke test command (5 epochs)
```
.\.venv\Scripts\python.exe scripts\train_yolo26_ppe.py --epochs 5 --imgsz 640 --batch 8 --workers 2 --seed 0 --name ppe_yolo26n_v29_smoke_e5
```
