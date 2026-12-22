---
order: 132
title: Point sampling designs (wave 3)
status: method work done: #1152, #1154 (0.2.11) and #1257 (0.2.12) merged. Open for the study re-run only, which Eric put after 0.2.12, so the row does not hold that release
owner: X151
next: register the re-run studies as the re-run thread reads them (`fixes/regen/screen/plan.md`), move `drtmle_stratified` from cleverly-tmle `reruns-pending.md` to `recorded-before.md` in the first such PR, then close. X313 owns the 0.2.12 exception and the df hold, X314 DR-TMLE in sparse regions, X315 the re-run's slightly over-wide reds.
fix: 1b | X151-F1, F5, F6 | blockers: short `supported` CIs (`findings/X151-F*`), X151; F2 fixed (#1012) | merged | none
fix: 5 | X151-F11 | major: `keep_learners` crashes designs, X151; fixed (#1024) | tests, merged | none
---

## Log

- 2026-12-22: F18 step 7 recorded as FAIL (#1983); Eric chose to ship with a stated exception; X313 opened for the df hold.
- 2026-12-22: the pre-merge review found DR-TMLE's calibrated SE wrong; it ships without it, X314 opened. Library PR 1257 opened.
- 2026-12-22: cleverly-tmle PR 1257 merged at `4940e26bc9f`. The row stays open for the re-run alone.
- 2026-12-22: first three re-run studies read; estimates unchanged and every new red too wide. X315 opened to own the calibration's 1% to 2%; X313 owns `kappa_cubic` EY0, which is the held factor. The ledger move is on cleverly-tmle branch `claude/x151-rerun-ledger`, waiting for the 0.2.12 merge.
- 2026-12-22: registration plan. All re-run studies go into one cleverly-tmle PR from `claude/x151-rerun-ledger` once 0.2.12 is on main. Three pending studies are gated: `multi_arm_tmle3` and `ctmle_oat_per_arm_parametric` have new over-wide reds (four truth rows, `kappa_cubic` EY0), and `two_phase_tmle` is not read yet. A red in a gated study needs Eric's named exception (`AcceptedRow` in `red_cells.py`), so ask him once, on one card, when the third is read.
- 2026-12-22: `multi_arm_tmle3`, `omitted_variable_bound_plugin` and `ctmle_oat_per_arm_parametric` are registered on `claude/x151-rerun-ledger` (`b901f6481b2`): tables, ledger, roadmap owners, dispositions, support limits, prose, audit screen and seed pin. Only the exception tests for the two gated studies still fail there, and they wait for Eric. The branch edits `src/`, so its PR waits for the 0.2.12 release runs.
