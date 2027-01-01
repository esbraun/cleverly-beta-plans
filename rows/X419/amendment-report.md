# X419 rev 2 — Ready for review

All five findings confirmed. The amended rule needs a second independent reading before implementation.

**Rule.** Check every fitted arm across all repeats, within each separately updated or evaluated fold and stratum, on positive-weight rows. If an arm has zero raw probability throughout a cell, name it and the cell in one recorded positivity warning per fit. Preserve estimates, intervals, labels and existing warnings, and add nothing in sweeps.

**Evidence and user impact.** The prototype flagged all six ATT, ATC and ATE cases in both directions and stayed silent on the logistic control. Nine paired fits retained identical estimates and limits. The three-repeat sweep went from 21 extra warnings to zero. One warning now covers all three repeats.

**Hardest inputs.** The proposed check caught 20 of 600 rows below the general warning threshold. A zero-weight prediction of .7 hid two zeros in one fold. A fit reporting only the control mean retained .522857 even though the unused treatment arm was zero.

**Open questions.** Report unused arms with conditional advice. Keep longitudinal warnings separate. A constant positive probability can leave the same bias without warning, so silence cannot validate the treatment fit.

**Studies and limits.** No reruns or new study, 0 study CPU-hours. The serial mirror replay took .0242 CPU-hours. Missing replicate files prevent draw counts. The prototype used compact diagnostic text and did not implement the proposed first-pass guard. Multiprocessing was disabled for the older tests. No library changes, commit or push.

## Commands and last results

- `date -u` at start — Fri Jan  1 19:26:03 UTC 2027
- The original workspace was gone. Repeated both filtered clones and sparse checkouts, then `git fetch origin 281d74590678eee1fc7c63b21f066eeef807c91f` and detached checkout — plans 281d74590, library ab7b9df6a.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` — wcwidth==0.9.4. Import resolved to tmle/src/cleverly/__init__.py.
- Serial mirror.py — all 18 lines matched. fix.py — stratum 1, 20 rows, general 0. sl.py — maxima [0. 1.]. sweep.py — 21 extra.
- `python probes/rev2.py` — extra 0, split [('1', 2, 2, 1, '0')].
- `python probes/rev2.py tests` — 259 passed, 2 deselected, 19 warnings in 319.48s. Separate worker selection — 2 passed in 0.43s.
- `git diff --check` and library status — clean. Sites reached were GitHub and PyPI package distribution.
- `date -u` at end — Fri Jan  1 19:40:30 UTC 2027

