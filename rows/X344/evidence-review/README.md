# Scripts of the check of the independent plan challenge

Run each with `PYTHONPATH=<cleverly-tmle>/src:<cleverly-tmle>` and Python 3.13.

- `routes.py`: findings 1, 6, 8, 9 and 10. The models that a dose fit runs, their ranks, the repeated panel fit, the rows of the path tests, the exact boundaries.
- `count.py`: finding 1. Recorded columns, limits and label of ten dose fits, on main and with `fix.patch`.
- `fix.patch`: the tried dose count, against `581e1a3a`. A prototype.
- `sign.py N STEP C DESIGN DRAWS`: finding 7. The drift of the limits by the width and the penalty of the mechanism.
- `sims.log`: findings 3 and 4, from `../evidence/pit_width.py`: `SWITCH=1.3 ... CW 2000 default 16 120`, `SWITCH=1.5 ... CWc 2000 default 16 120`, and law C with `inter` at 2,000, 8,000 and 20,000 rows (16, 32 and 50 columns).
