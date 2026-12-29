# PPE Dataset Audit Report ? Construction Site Safety v29 (YOLO)

- Generated: 2026-12-23T20:52:00.253903+05:30
- Dataset: `datasets/Construction-Site-Safety-v29/` (extracted from original ZIP)
- Original ZIP (untouched): `C:\Users\malle\Downloads\Construction Site Safety.v29i.yolo26.zip`
- ZIP size: 97666675 bytes
- ZIP SHA-256: `14edc286529419e21e8dee7418273d9330b0431db4dc094c3ae79f52100e0abc`
- Validation script: `scripts/validate_ppe_dataset.py`
- Validation JSON: `reports/dataset_validation_v29.json`

## Safety / Integrity Actions

- Original ZIP was NOT modified, moved, or deleted.
- v28 (`archive (1).zip`) was NOT merged/touched.
- No original files were deleted. Leaked train copies were MOVED to quarantine (preserved).
- Backup created before modifying `data.yaml`: `_backup/pre_fix/data.yaml` (SHA-256 `c5d11cafd0bbd6bfb37e52c1388dd63b5c16dc84b9fdcc3f19d67b12ef5e7f98`), verified identical to pre-edit original.
- Current `data.yaml` SHA-256: `57beee20ef14a55eccefcf9110a971c6226666c5bbefd161e3066a7b1e2c7a03` (modified as intended; backup remains intact).
- SHA-256 manifest written for all moved files: `_backup/pre_fix/leakage_manifest.csv` (48 rows).

## data.yaml (fixed)

Paths were corrected to resolve from dataset root (`path: .`).
```yaml
# Fixed paths (original backed up at _backup/pre_fix/data.yaml)
# Original Roboflow export used ../train/images etc., which breaks when
# data.yaml is at the dataset root.
path: .
train: train/images
val: valid/images
test: test/images

nc: 10
names: ['Hardhat', 'Mask', 'NO-Hardhat', 'NO-Mask', 'NO-Safety Vest', 'Person', 'Safety Cone', 'Safety Vest', 'machinery', 'vehicle']

roboflow:
  workspace: roboflow-universe-projects
  project: construction-site-safety
  version: 29
  license: CC BY 4.0
  url: https://universe.roboflow.com/roboflow-universe-projects/construction-site-safety/dataset/29
```

## Class Names / IDs (verified)

| ID | Class name |
|---:|---|
| 0 | `Hardhat` |
| 1 | `Mask` |
| 2 | `NO-Hardhat` |
| 3 | `NO-Mask` |
| 4 | `NO-Safety Vest` |
| 5 | `Person` |
| 6 | `Safety Cone` |
| 7 | `Safety Vest` |
| 8 | `machinery` |
| 9 | `vehicle` |

- `nc`: 10 (matches 10 names)

## Actual File Counts (after changes)

| Split | Images | Labels | Boxes | Empty label files (background) | Unmatched images | Unmatched labels | Corrupt images | Bad lines | OOB boxes | Zero/neg boxes | Dup hashes within split |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| train | 1539 | 1539 | 21902 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| val | 114 | 114 | 697 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| test | 82 | 82 | 760 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| quarantine (preserved, not used) | 24 | 24 | (not counted) | - | - | - | - | - | - | - | - |

## Cross-Split Source Leakage Investigation (8 cases)

Leakage rule: same Roboflow source base name (filename with `_jpg.rf.<32-hex>` suffix stripped) appearing in more than one split. All 8 cases were verified against the ZIP/extracted files; each had exactly 1 image+label in test/valid and 3 image+label augmented copies in train. SHA-256 confirmed all copies are different augmented variants (not byte-identical), so they are same-source leakage risk.

Action taken: **moved only the 24 train image + 24 train label files (48 total) to `_quarantine_cross_split_leakage/train/`**. The 8 eval-side files (2 test, 6 valid) were left untouched. No files deleted.

### IMG_0871_mp4-23 (kept in `test`; moved 3 train pairs)
- MOVED `train/images/IMG_0871_mp4-23_jpg.rf.54190dc3f03b176ba1d4e7de26c77d85.jpg` -> `_quarantine_cross_split_leakage/train/images/IMG_0871_mp4-23_jpg.rf.54190dc3f03b176ba1d4e7de26c77d85.jpg` (57893 B, sha256 `15723ec6385ba9a5d62edfcc11fd92165a5a98aa489956a77335cea0f73ce521`)
- MOVED `train/labels/IMG_0871_mp4-23_jpg.rf.54190dc3f03b176ba1d4e7de26c77d85.txt` -> `_quarantine_cross_split_leakage/train/labels/IMG_0871_mp4-23_jpg.rf.54190dc3f03b176ba1d4e7de26c77d85.txt` (461 B, sha256 `47bda35f72c3fe93823ac2498b13ebdcd35951852675fa00e2fdf612661c803e`)
- MOVED `train/images/IMG_0871_mp4-23_jpg.rf.a0d01674c89ccca8c5d63f96fcd9ece9.jpg` -> `_quarantine_cross_split_leakage/train/images/IMG_0871_mp4-23_jpg.rf.a0d01674c89ccca8c5d63f96fcd9ece9.jpg` (37372 B, sha256 `d5a88266166d3ff1c3486b3f3d79d56e8a8fc214c7b5cc9f9c773993aa73248c`)
- MOVED `train/labels/IMG_0871_mp4-23_jpg.rf.a0d01674c89ccca8c5d63f96fcd9ece9.txt` -> `_quarantine_cross_split_leakage/train/labels/IMG_0871_mp4-23_jpg.rf.a0d01674c89ccca8c5d63f96fcd9ece9.txt` (493 B, sha256 `06d8ea414196b5cdc7b4b770be8fb648b48b34b125d7bfc56885e27ed528d198`)
- MOVED `train/images/IMG_0871_mp4-23_jpg.rf.bd1345b1e2c9f3b44a7827801b7c9b6a.jpg` -> `_quarantine_cross_split_leakage/train/images/IMG_0871_mp4-23_jpg.rf.bd1345b1e2c9f3b44a7827801b7c9b6a.jpg` (43224 B, sha256 `b89c88068fe3ca3fee1dfddb19a11b1845d59aeaff779459138a9ac3644ab67b`)
- MOVED `train/labels/IMG_0871_mp4-23_jpg.rf.bd1345b1e2c9f3b44a7827801b7c9b6a.txt` -> `_quarantine_cross_split_leakage/train/labels/IMG_0871_mp4-23_jpg.rf.bd1345b1e2c9f3b44a7827801b7c9b6a.txt` (1191 B, sha256 `833c91f85af463fddf17c7b14f75e9a8d7a5b653e036223dba9f3aae10758c57`)
### IMG_3103_mp4-17 (kept in `valid`; moved 3 train pairs)
- MOVED `train/images/IMG_3103_mp4-17_jpg.rf.43aa50d83f738fb1eaf4f453ac235aed.jpg` -> `_quarantine_cross_split_leakage/train/images/IMG_3103_mp4-17_jpg.rf.43aa50d83f738fb1eaf4f453ac235aed.jpg` (53881 B, sha256 `733d51754f3799b27fd5fbcc34a7eb49455f128a100c758e3c5c6fd28bf78e68`)
- MOVED `train/labels/IMG_3103_mp4-17_jpg.rf.43aa50d83f738fb1eaf4f453ac235aed.txt` -> `_quarantine_cross_split_leakage/train/labels/IMG_3103_mp4-17_jpg.rf.43aa50d83f738fb1eaf4f453ac235aed.txt` (491 B, sha256 `b84595654d4ddd6902d24e615ed442e036fa7f096cdf7733186a90f20d82a9ba`)
- MOVED `train/images/IMG_3103_mp4-17_jpg.rf.ae4c68f2f0bc71a68430003f1dd7d18f.jpg` -> `_quarantine_cross_split_leakage/train/images/IMG_3103_mp4-17_jpg.rf.ae4c68f2f0bc71a68430003f1dd7d18f.jpg` (59557 B, sha256 `82281eb9a64e57c29aea701b69d6ebb784783d4c7c6abc03c259febe2bc04edd`)
- MOVED `train/labels/IMG_3103_mp4-17_jpg.rf.ae4c68f2f0bc71a68430003f1dd7d18f.txt` -> `_quarantine_cross_split_leakage/train/labels/IMG_3103_mp4-17_jpg.rf.ae4c68f2f0bc71a68430003f1dd7d18f.txt` (268 B, sha256 `72e7af7d20f3f29e7ea3bc37f44519c77fca1a9f8ef548600d28c3f0716228c9`)
- MOVED `train/images/IMG_3103_mp4-17_jpg.rf.c3e42f03b8033f6c41f3ee10f6ed47b1.jpg` -> `_quarantine_cross_split_leakage/train/images/IMG_3103_mp4-17_jpg.rf.c3e42f03b8033f6c41f3ee10f6ed47b1.jpg` (56356 B, sha256 `16be83b75e1a7f47b9195c72ede38bb48a36925c661befc670b8e76cda5e0399`)
- MOVED `train/labels/IMG_3103_mp4-17_jpg.rf.c3e42f03b8033f6c41f3ee10f6ed47b1.txt` -> `_quarantine_cross_split_leakage/train/labels/IMG_3103_mp4-17_jpg.rf.c3e42f03b8033f6c41f3ee10f6ed47b1.txt` (3017 B, sha256 `52095bf95eb9707fbabac9e4c184b7ef8143fffba2750547463db7022fef96e9`)
### Movie-on-10-31-22-at-10_08-AM_mov-13 (kept in `valid`; moved 3 train pairs)
- MOVED `train/images/Movie-on-10-31-22-at-10_08-AM_mov-13_jpg.rf.55c92988bbf122b1329f5ac92ebd4710.jpg` -> `_quarantine_cross_split_leakage/train/images/Movie-on-10-31-22-at-10_08-AM_mov-13_jpg.rf.55c92988bbf122b1329f5ac92ebd4710.jpg` (37846 B, sha256 `0610bd3cf19ddfe00210f69202c25b8d189babdf2cb31ea1a6067fc79e87b4f4`)
- MOVED `train/labels/Movie-on-10-31-22-at-10_08-AM_mov-13_jpg.rf.55c92988bbf122b1329f5ac92ebd4710.txt` -> `_quarantine_cross_split_leakage/train/labels/Movie-on-10-31-22-at-10_08-AM_mov-13_jpg.rf.55c92988bbf122b1329f5ac92ebd4710.txt` (397 B, sha256 `d037033f6e5da0ed19e48a30b8524bb98a90bf2a90f629ed8835c9e9165cfe86`)
- MOVED `train/images/Movie-on-10-31-22-at-10_08-AM_mov-13_jpg.rf.6fbd987c24954f10d38558ad93503a85.jpg` -> `_quarantine_cross_split_leakage/train/images/Movie-on-10-31-22-at-10_08-AM_mov-13_jpg.rf.6fbd987c24954f10d38558ad93503a85.jpg` (50699 B, sha256 `489d1e65aab1a3f0a0f5438ddbdaf069ad96e363858581cb90a5f38f656847ad`)
- MOVED `train/labels/Movie-on-10-31-22-at-10_08-AM_mov-13_jpg.rf.6fbd987c24954f10d38558ad93503a85.txt` -> `_quarantine_cross_split_leakage/train/labels/Movie-on-10-31-22-at-10_08-AM_mov-13_jpg.rf.6fbd987c24954f10d38558ad93503a85.txt` (703 B, sha256 `ea68e9a970bbe47c9cfd6c70bbc0722d5790cd8e4ccd1f1d277c7e543b4fea0e`)
- MOVED `train/images/Movie-on-10-31-22-at-10_08-AM_mov-13_jpg.rf.bfd71f338e23b812581694e464d2e03e.jpg` -> `_quarantine_cross_split_leakage/train/images/Movie-on-10-31-22-at-10_08-AM_mov-13_jpg.rf.bfd71f338e23b812581694e464d2e03e.jpg` (41610 B, sha256 `e55a2087485c04a84da0043f7fbc25bbc7e4093fcff30c5783758164c6344950`)
- MOVED `train/labels/Movie-on-10-31-22-at-10_08-AM_mov-13_jpg.rf.bfd71f338e23b812581694e464d2e03e.txt` -> `_quarantine_cross_split_leakage/train/labels/Movie-on-10-31-22-at-10_08-AM_mov-13_jpg.rf.bfd71f338e23b812581694e464d2e03e.txt` (393 B, sha256 `ebec003a54871e7ac8cdda1d2fe7b5967c70d434c7e755691f1bc5ce92dff662`)
### image_55 (kept in `test`; moved 3 train pairs)
- MOVED `train/images/image_55_jpg.rf.3be3a7047ec048945b9452a21dd8d389.jpg` -> `_quarantine_cross_split_leakage/train/images/image_55_jpg.rf.3be3a7047ec048945b9452a21dd8d389.jpg` (65138 B, sha256 `084e5f644d977a629ef8003c533a6bc94d67627172c522f24f282392ecd677be`)
- MOVED `train/labels/image_55_jpg.rf.3be3a7047ec048945b9452a21dd8d389.txt` -> `_quarantine_cross_split_leakage/train/labels/image_55_jpg.rf.3be3a7047ec048945b9452a21dd8d389.txt` (1136 B, sha256 `e3d6aecc6110bceeae8ea132c238e772e5575974a1672a651ad41bc4b3f3dd5e`)
- MOVED `train/images/image_55_jpg.rf.57b3fe4949a1e44d1655b23d8af1e6ee.jpg` -> `_quarantine_cross_split_leakage/train/images/image_55_jpg.rf.57b3fe4949a1e44d1655b23d8af1e6ee.jpg` (49676 B, sha256 `56149d6bb84236529eea424b2df852c189b3ea55afef2bf0928b156d68140394`)
- MOVED `train/labels/image_55_jpg.rf.57b3fe4949a1e44d1655b23d8af1e6ee.txt` -> `_quarantine_cross_split_leakage/train/labels/image_55_jpg.rf.57b3fe4949a1e44d1655b23d8af1e6ee.txt` (664 B, sha256 `8b8142066422e4fd20de8d1c40bd23341a1a380ff5f49049e2a355e65339ef1d`)
- MOVED `train/images/image_55_jpg.rf.d3b47922bc0b4602b0a021eb8c69588e.jpg` -> `_quarantine_cross_split_leakage/train/images/image_55_jpg.rf.d3b47922bc0b4602b0a021eb8c69588e.jpg` (46929 B, sha256 `95097e86d8078119375db9bbf19ba6fe0872dac77fb7a71e0c368c027ab8aff5`)
- MOVED `train/labels/image_55_jpg.rf.d3b47922bc0b4602b0a021eb8c69588e.txt` -> `_quarantine_cross_split_leakage/train/labels/image_55_jpg.rf.d3b47922bc0b4602b0a021eb8c69588e.txt` (435 B, sha256 `d25ceb55edf870c7443cf6405071ec0dc134027c002b2e4e9aec43a08813e3fc`)
### youtube-260 (kept in `valid`; moved 3 train pairs)
- MOVED `train/images/youtube-260_jpg.rf.bd218126d9cfdf1520ba87d293f81846.jpg` -> `_quarantine_cross_split_leakage/train/images/youtube-260_jpg.rf.bd218126d9cfdf1520ba87d293f81846.jpg` (70114 B, sha256 `6fb545b5e01f5789175291dfd4df7bcc5eae09f120ba6405da87a6db8a109c5a`)
- MOVED `train/labels/youtube-260_jpg.rf.bd218126d9cfdf1520ba87d293f81846.txt` -> `_quarantine_cross_split_leakage/train/labels/youtube-260_jpg.rf.bd218126d9cfdf1520ba87d293f81846.txt` (1727 B, sha256 `e46111f064aa2b1472c43411c06cb8b28e1ed8bce4dd4c3923b4afb7e16daaee`)
- MOVED `train/images/youtube-260_jpg.rf.cc6f547ccc932f91ee057b3197294287.jpg` -> `_quarantine_cross_split_leakage/train/images/youtube-260_jpg.rf.cc6f547ccc932f91ee057b3197294287.jpg` (58008 B, sha256 `3b390ea3284d2fb57955b617541c04b0c935638c91977543b27aafd93881b395`)
- MOVED `train/labels/youtube-260_jpg.rf.cc6f547ccc932f91ee057b3197294287.txt` -> `_quarantine_cross_split_leakage/train/labels/youtube-260_jpg.rf.cc6f547ccc932f91ee057b3197294287.txt` (331 B, sha256 `38db784dbb4b7a896a95497c957301d71c1f0a9d143de4cf9b03667bc170fe49`)
- MOVED `train/images/youtube-260_jpg.rf.d051dce63707e26493700ce2874eff41.jpg` -> `_quarantine_cross_split_leakage/train/images/youtube-260_jpg.rf.d051dce63707e26493700ce2874eff41.jpg` (53248 B, sha256 `53a64448bcf446792184016f65b435ad96c8262be5080cf6f1f386d724fbc84b`)
- MOVED `train/labels/youtube-260_jpg.rf.d051dce63707e26493700ce2874eff41.txt` -> `_quarantine_cross_split_leakage/train/labels/youtube-260_jpg.rf.d051dce63707e26493700ce2874eff41.txt` (461 B, sha256 `8e2d8d6d4ce10e145a5eb61112ee06170d4d578463ed76fab0a7ff4fb31d4bcd`)
### youtube-391 (kept in `valid`; moved 3 train pairs)
- MOVED `train/images/youtube-391_jpg.rf.02fd4a81b4e11bffbc8ae2172c999f2e.jpg` -> `_quarantine_cross_split_leakage/train/images/youtube-391_jpg.rf.02fd4a81b4e11bffbc8ae2172c999f2e.jpg` (33637 B, sha256 `e8365c3c23f48f85890acd8f47986140ff23ee95c9ff916e3eebf9d3b5e3bc6e`)
- MOVED `train/labels/youtube-391_jpg.rf.02fd4a81b4e11bffbc8ae2172c999f2e.txt` -> `_quarantine_cross_split_leakage/train/labels/youtube-391_jpg.rf.02fd4a81b4e11bffbc8ae2172c999f2e.txt` (192 B, sha256 `e131358b9393e0b23ca544c1d4ddc7958f96e36428543bc5f3403fc190ab1dda`)
- MOVED `train/images/youtube-391_jpg.rf.228d2681a2462fa56f152b8f5b2dcc14.jpg` -> `_quarantine_cross_split_leakage/train/images/youtube-391_jpg.rf.228d2681a2462fa56f152b8f5b2dcc14.jpg` (42319 B, sha256 `c420158cca3eb4b78fb9fa53168285de3d74bc2c0677b3ca1bf7bd08ca5260ab`)
- MOVED `train/labels/youtube-391_jpg.rf.228d2681a2462fa56f152b8f5b2dcc14.txt` -> `_quarantine_cross_split_leakage/train/labels/youtube-391_jpg.rf.228d2681a2462fa56f152b8f5b2dcc14.txt` (146 B, sha256 `ef69464229cc451e57b6fa5968ae48ac12dc96ad2b49d43960f27576b229b2be`)
- MOVED `train/images/youtube-391_jpg.rf.34c2b9be87179c8609a0f28a9d4abe9a.jpg` -> `_quarantine_cross_split_leakage/train/images/youtube-391_jpg.rf.34c2b9be87179c8609a0f28a9d4abe9a.jpg` (31916 B, sha256 `53f9b009a32debf3cf43c676e84837ced92cf9702f8ede58e37126b66becdbcc`)
- MOVED `train/labels/youtube-391_jpg.rf.34c2b9be87179c8609a0f28a9d4abe9a.txt` -> `_quarantine_cross_split_leakage/train/labels/youtube-391_jpg.rf.34c2b9be87179c8609a0f28a9d4abe9a.txt` (281 B, sha256 `81de4181045655ac06452d0e7fb9718fae7a989dd9b1cd20218ccc2ee406e8e8`)
### youtube-504 (kept in `valid`; moved 3 train pairs)
- MOVED `train/images/youtube-504_jpg.rf.866f6cc67923f577c85e1a5f287cbb7b.jpg` -> `_quarantine_cross_split_leakage/train/images/youtube-504_jpg.rf.866f6cc67923f577c85e1a5f287cbb7b.jpg` (46370 B, sha256 `4cda2532992876aac763b5bd45d8eb1c5f73123ad8f37d0536254aaa7af7ee96`)
- MOVED `train/labels/youtube-504_jpg.rf.866f6cc67923f577c85e1a5f287cbb7b.txt` -> `_quarantine_cross_split_leakage/train/labels/youtube-504_jpg.rf.866f6cc67923f577c85e1a5f287cbb7b.txt` (464 B, sha256 `84d6653b8c44e9497ad9bb7b3e3c727d15adbc2cb6cb98d66f5825666ce56b84`)
- MOVED `train/images/youtube-504_jpg.rf.dd126e97d7d53873004171b3f8a47819.jpg` -> `_quarantine_cross_split_leakage/train/images/youtube-504_jpg.rf.dd126e97d7d53873004171b3f8a47819.jpg` (48412 B, sha256 `9e45555084e0b4b564123a9c83e84df24546bef3dcd92d1dd8921238d24be472`)
- MOVED `train/labels/youtube-504_jpg.rf.dd126e97d7d53873004171b3f8a47819.txt` -> `_quarantine_cross_split_leakage/train/labels/youtube-504_jpg.rf.dd126e97d7d53873004171b3f8a47819.txt` (933 B, sha256 `cfe3b622a1f9691303e7f84dc300217caff514f1614c1d467319579320dda0a7`)
- MOVED `train/images/youtube-504_jpg.rf.fc0e420797730fa833f5a84a4a760ca3.jpg` -> `_quarantine_cross_split_leakage/train/images/youtube-504_jpg.rf.fc0e420797730fa833f5a84a4a760ca3.jpg` (46826 B, sha256 `9a136ee9f2b6a6f9bfa91f7fe18c053589f9151885c5c1d5df7b3da09d3d0862`)
- MOVED `train/labels/youtube-504_jpg.rf.fc0e420797730fa833f5a84a4a760ca3.txt` -> `_quarantine_cross_split_leakage/train/labels/youtube-504_jpg.rf.fc0e420797730fa833f5a84a4a760ca3.txt` (454 B, sha256 `ff8d92fd51f5f48de4722a2ea36fd1e8daaee529a713bec60ecf14e0553aacfe`)
### youtube-51 (kept in `valid`; moved 3 train pairs)
- MOVED `train/images/youtube-51_jpg.rf.1f82498d01f0f0d0d1b65bba84e19b53.jpg` -> `_quarantine_cross_split_leakage/train/images/youtube-51_jpg.rf.1f82498d01f0f0d0d1b65bba84e19b53.jpg` (39999 B, sha256 `520bc5a20837044dbcbb5744c2cc8c2a5422a091fd5c2cd979d941c18c47158e`)
- MOVED `train/labels/youtube-51_jpg.rf.1f82498d01f0f0d0d1b65bba84e19b53.txt` -> `_quarantine_cross_split_leakage/train/labels/youtube-51_jpg.rf.1f82498d01f0f0d0d1b65bba84e19b53.txt` (570 B, sha256 `904f67ad55f95060f3dc9c30a4ab2a6c6e6a2f650483f4bfa35c52b6b8e61167`)
- MOVED `train/images/youtube-51_jpg.rf.5dd24e67030189739b5013117cca739e.jpg` -> `_quarantine_cross_split_leakage/train/images/youtube-51_jpg.rf.5dd24e67030189739b5013117cca739e.jpg` (46395 B, sha256 `e701aefa712f66862b2841b8d9f96bedfa81c194e9f9715506459d17b721448b`)
- MOVED `train/labels/youtube-51_jpg.rf.5dd24e67030189739b5013117cca739e.txt` -> `_quarantine_cross_split_leakage/train/labels/youtube-51_jpg.rf.5dd24e67030189739b5013117cca739e.txt` (309 B, sha256 `823f93c7f17eae233cb1932e668e4f2d7856284b099c3618449302a1b78364a5`)
- MOVED `train/images/youtube-51_jpg.rf.be996aa87fe3086f6f2238a32937f18a.jpg` -> `_quarantine_cross_split_leakage/train/images/youtube-51_jpg.rf.be996aa87fe3086f6f2238a32937f18a.jpg` (44036 B, sha256 `a8285bb8bd8ca1d8806e8ea852bec5dddb6429135b8be390887f5997f6628345`)
- MOVED `train/labels/youtube-51_jpg.rf.be996aa87fe3086f6f2238a32937f18a.txt` -> `_quarantine_cross_split_leakage/train/labels/youtube-51_jpg.rf.be996aa87fe3086f6f2238a32937f18a.txt` (974 B, sha256 `976d75b04d741dd320f4d65659baabf52621b8f5c7f531a933e0959313a5eb82`)

## Class Distribution / Imbalance

| ID | Class | Train | Valid | Test | Total |
|---:|---|---:|---:|---:|---:|
| 0 | `Hardhat` | 1958 | 79 | 110 | 2147 |
| 1 | `Mask` | 963 | 21 | 28 | 1012 |
| 2 | `NO-Hardhat` | 1362 | 69 | 41 | 1472 |
| 3 | `NO-Mask` | 1918 | 74 | 79 | 2071 |
| 4 | `NO-Safety Vest` | 2425 | 106 | 90 | 2621 |
| 5 | `Person` | 5732 | 166 | 174 | 6072 |
| 6 | `Safety Cone` | 1914 | 44 | 92 | 2050 |
| 7 | `Safety Vest` | 1839 | 41 | 61 | 1941 |
| 8 | `machinery` | 2964 | 55 | 44 | 3063 |
| 9 | `vehicle` | 827 | 42 | 41 | 910 |

- Imbalance ratio (max/min total boxes): **6.6725:1**
- Most frequent: {'id': 5, 'name': 'Person', 'boxes': 6072}
- Least frequent: {'id': 9, 'name': 'vehicle', 'boxes': 910}

## Empty Label Files (legitimate background images) ? preserved

- train: 5 empty-label files. Examples: class2_074_jpg.rf.1249777bf485cbf9dfb8e204f310cc0a.txt, image_321_jpg.rf.fe5b1c959588fed08131291b724ab2a9.txt, image_784_jpg.rf.465c3e8c1929381ad1c3639545f76416.txt, youtube-252_jpg.rf.9ffc6009bc454112af1f6f6f669d91fe.txt, youtube-534_jpg.rf.0f42ad694a686a299306f25ffe5fa32d.txt
- val: 10 empty-label files. Examples: airport_inside_0115_jpg.rf.8277ce4e71886a343bfdb10ce7fb6d4a.txt, casino_0448_jpg.rf.090df4137a5926092c541ee5c6918868.txt, hospital-corridor_jpg.rf.bbac7f39a08bac2b0363ee9682bd86b2.txt, shakespearebookshop_jpg.rf.9a14dbfdd07d9a0cc916cffef0194245.txt, youtube-232_jpg.rf.f92f310106a11e01495ce8bfae0f9b5a.txt
- test: 8 empty-label files. Examples: 3e7e40981ddd4cdb055c7ffe4c2af5d8_jpg.rf.bac50dc18195e9aeb6f3a21782a3efcb.txt, bookstore_44_08_flickr_jpg.rf.244b6f308c529933af798c4063e58601.txt, Bookstore_More_Merchandise_jpg.rf.7ab5add3e28ced74f9b316e794cc04d2.txt, Inside-merge_mov-58_jpg.rf.50147e19cb655e74c2df0047113e82b2.txt, librairie_51_jpg.rf.56b0500ae2ad3820b4286133b627e59c.txt

## Validation Result

- PASS: **True**
- Hard errors: []
- Warnings: []
- Cross-split exact duplicate images: 0
- Cross-split source-base leakage: 0

## Remaining Issues / Recommendations (not auto-fixed)

- **Class imbalance** remains (Person 6072 vs vehicle 910, ~6.67:1). Consider class-weighted loss/sampling during training; do not oversample val/test.
- **Small eval sets** (valid 114 images / 697 boxes; test 82 / 760). Metrics may be noisy; use an independent real-world test set when possible.
- **23 empty-label background images** are preserved (intentional). Confirm they represent true negatives for your deployment domain.
- **Class name casing is inconsistent** in source (`NO-Hardhat`, `Safety Vest` vs `machinery`, `vehicle`); keep mapping explicit in training/inference code.
- **Dataset is Roboflow-augmented** (3x) and resized to 640x640. Avoid excessive additional augmentation that distorts PPE details.
- **Only this dataset was prepared.** v28 (`archive (1).zip`) was not merged; do not mix v28/v29 splits.
- **No model training was started.**

## Conclusion

The v29 dataset is extracted, backup-verified, path-fixed, leakage-quarantined (with manifest), and passes structural validation (pairing, labels, bounds, corruption, duplicates, leakage). It is **structurally ready for YOLO training after you review the remaining class-imbalance/eval-size caveats**.
