# Scripts of the check of the independent plan challenge

Run each with `PYTHONPATH=<cleverly-tmle>/src:<cleverly-tmle>` and Python 3.13.

- `routes.py`: findings 1, 6, 8, 9 and 10. The models that a dose fit runs, their ranks, the repeated panel fit, the rows of the path tests, the exact boundaries.
- `count.py`: finding 1. Recorded columns, limits and label of ten dose fits, on main and with `fix.patch`.
- `fix.patch`: the tried dose count, against `581e1a3a`. A prototype.
- `sign.py N STEP C DESIGN DRAWS`: finding 7. The drift of the limits by the width and the penalty of the mechanism.
- `sims.log`: findings 3 and 4, from `../evidence/pit_width.py`: `SWITCH=1.3 ... CW 2000 default 16 120`, `SWITCH=1.5 ... CWc 2000 default 16 120`, and law C with `inter` at 2,000, 8,000 and 20,000 rows (16, 32 and 50 columns).

# Scripts of the check of the review of the finished change

Run from a cleverly-tmle checkout with `PYTHONPATH=src:.`, Python 3.13 and one BLAS thread. "Before" is `fcc4c4cb`, "after" is that commit with `change-fix.patch`, a tried prototype and not reviewed code.

- `change_gate.py`, `change_widths.py`: finding 1. The planted wrong width, and the widths of one fit of each one-member cell at its declared rows.
- `change_cox.py`: finding 2.
- `change_dose.py`, `change_same_fit.py`: finding 3. Counts, ranks and labels, and two spellings of one model.
- `change_counts.py`: findings 2 to 4 and what the review missed. Each count against the rank of its design, before and after (`change_counts-*.log`).
- `change_coverage.py ROWS ATOMS DEGREE DRAWS`: finding 3. Coverage of the limits.
- `change_panel.py`: finding 4. `change_match.py`: finding 5, 20 keys.
- `change_study_keys.py`: a hash of one key of every cell and one primary fit, equal before and after.

# Scripts of the check of the repeat review

"Before" is cleverly-tmle `848d8ce6`, "after" is that commit with `repeat-fix.patch`.

- `repeat_fuzz.py SEED CASES`: random pipelines of one to three steps, each count against the rank of its design (seeds 1 and 2, 700 cases each, `repeat_fuzz-*.log`).
- `repeat_monotone.py MAIN`: each repaired count is main's count or no count. `MAIN` is `src/cleverly/_design_width.py` of `6c3037ae`.
- `repeat_public.py`: the review's cases through public fits. `change_study_keys.py` was run again.
