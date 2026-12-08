# Figures of the data descriptor

Scripts that recompute every figure and every number of the data descriptor
("A multimodal process–image–3D dataset of robotic GMAW bead-on-plate welds with synergic parameter variation")
from the released data only.

```
python3 paper1/paper1_figs.py . out/
```

Output: `P1_F1 … P1_F7` as PDF and 300 dpi PNG, `_numbers.json` (median log interval, logs with > 1 s dropout,
segment count, image–CSV correlation and the shift test), `_pieces.csv` and `_seams.csv`.

| File | Purpose |
| --- | --- |
| `paper1_figs.py` | loads `datasets/welding_experiments_v1` and `datasets/welding_seam_images_v1`, segments arc-on intervals by TorchSignal, draws Figures 1–7 |
| `style.py` | shared matplotlib style |
| `plyio.py` | PLY reader and plate-frame alignment (RANSAC plane fit) used for the height map in Figure 3e |

Requirements: Python ≥ 3.9, numpy, pandas, matplotlib, Pillow. Run time about 15 s.

The pose-based seam boundaries in `datasets/derived/seam_segments_v2.csv` are produced by
`TRL5/robotvis_validacio/eszkozok/szakaszolo_v2.py`; the blind-annotation evaluation is
`TRL5/robotvis_validacio/eszkozok/02_annotacio_kiertekelo.py`.
