# Review 3 of `plan-remaining.md` (rev 3)

2026-12-24. Plan at plans commit e53cb3cb, code at cleverly-tmle eccc61e2. Stage: plan review, narrow repeat. Scope: the
remediation of review 2 (R1 to R4, r1 to r4, n1) and the text it changed. Nothing else was reviewed again.

**Verdict: NOT READY.** 0 blockers, 2 majors, 3 minors. Both majors are gates that some terms or studies pass without being
tested. Each is a text fix of one or two sentences.
Runs: `OMP_NUM_THREADS=1`, the repository's `.venv`, at most two processes. "Prototype" is `remaining/glmpatch.py`. The
scripts were scratch and are deleted.
## Majors
**S1. D2 reads one whole peak per cell, and the band hides the terms that the one-at-a-time cells are there to fit (R4 is
partly fixed).** The model takes the largest phase, and the plan reads only the resident peak of the whole fit. The band
buffer is about the same size from 16,000 rows to a million (`estimators/_memory.py:279`), and it sets the peak in the
default two-regimen fit at 20k rows and p up to 50. Harness law, prototype, traced peak:

| cell | band on (default) | `simultaneous=False` |
| --- | --- | --- |
| 20k x 20, `gcomp` / `ipw` | 69.1 / 70.0 MB | 43.7 / 42.5 MB |
| 20k x 50, `gcomp` / `ipw` | 69.1 / 70.0 MB | 55.7 / 52.0 MB |
| 20k x 50, 6 regimens, `gcomp` / `ipw` | 98.2 / 102.6 MB | 83.0 / 82.3 MB |

Going from p = 20 to p = 50 does not move the peak at all. At 20k x 50 a setting can add 13 to 18 MB to the model or curve
phase unseen. The survival, cause, treatment-level and policy-level rows all sit there. A constant that no reading
sets can come out as zero, and the check cells have the same blind spot, so the gate passes. The error would show in a larger
fit, where the model phase leads. Fix: read each phase, as `structural_run.py` does. Fit the constants on the per-phase
traced peaks, and use the summed resident peak for the margin, the worker term and section 4's gate. Require that each
constant is set by at least one fit reading of its own phase.

**S2. Ten primary replicates of four named studies make no `GLM.fit` call, so their agreement gate tests nothing.** The count
rule includes the property modules, but the gate ("ten replicates of each study on a changed path") does not. One replicate
of the primary `draw_and_fit`, `n_jobs=1`:

| study | primary | one property replicate |
| --- | --- | --- |
| `refuter_calibration_band` | 0 | 1,230 |
| `few_cluster_floor_ltmle` | 0 | 1,128 |
| `few_cluster_floor_tmle` | 0 | not counted (over 2 minutes); `GLM` is in the property fits, `few_cluster_floor_tmle.py:552`, `:650` |
| `inverse_weight_calibration_longitudinal` | 0 | not counted (over 2 minutes); `GLM` in the learned groups, `:576` |

These studies would be bitwise equal and be recorded as standing on a paired agreement that never ran the changed code. Fix:
run the ten replicates in each phase, primary or property, whose count is above zero, and report the count beside the
agreement. A phase with no call is not evidence.
## Minors
- **T1. `few_cluster_point_estimands` cannot take a `recorded-before.md` row.** It is in `tests/canonical/reruns-pending.md`
  (fix 6), and a study is never in both ledgers (`test_a_study_is_never_both_dated_and_pending`). CI would catch it. Exempt a
  pending study: name it in the PR body, and leave its pending row. It is the only named study in that ledger. Of the 30
  others, 14 already have a `recorded-before.md` row (`hazard_multinode`, the control, included), which is extended, not
  repeated.
- **T2. The permutation exemption must say what is permuted.** On a whole fixture, a row permutation also changes the folds
  and the simulation draws. Largest relative change of a level over seeds 0 to 4, n = 2,000: 0 for `gcomp` and in-sample
  `LTMLE`, 7.1e-4 for the g-formula, 3.3e-3 for `LTMLE` with 5 folds. Ten times that is 0.7% to 3%, which hides a real
  defect. Say that the rows of each `GLM.fit` call are permuted, with folds and draws kept on their units. Impact is low: the
  largest condition number in one primary replicate of 15 named studies with a call was 43, so no study should use the
  exemption.
- **T3. The two `final` cells of `allowance-h.jsonl` do not hold out a configuration.** One is the resident reading of
  `a-glm-mtp-w60-B40-n5000` and the other the traced reading of `a-glm-sdr_mtp-w60-B40-n5000`. The other reading of each cell
  is in the fitted set. Add one new configuration for `LTMLE` and one for `SDR`, listed before any run, as for the other two
  grids.
## Remediation of review 2
| finding | state | check |
| --- | --- | --- |
| R1 | fixed | the eleven are named and each has a manifest; the count rule covers property modules; `hazard_multinode` is a control. The gate that uses the list: S2 |
| R2 | fixed | the class matches `testing-strategy.md`: a study on the path *stands*, with a row, a note and a judgement; a study with no call is unaffected. T1 |
| R3 | fixed | the band is fixed now and can fail: a held-out or scikit-learn cell can fall under 1.0, and any cell over 3.5. T3 |
| R4 | partly fixed | the split is by cell, and each listed setting has a fit and a check cell; the draw counts vary and the peak is summed over workers. S1 |
| r1 | fixed | as proposed; T2 |
| r2, r3, r4, n1 | fixed | mean scale named, a differing step count stops the part; 64 MB floor, which the 20k x 100 and 60k cells exceed; selection reading recorded, wider and base cells to come; wording |
## Other checks
- **D1 is reachable.** All 172 committed structural and blip records read 1.03 to 1.93 against the shipped constants. The two
  prototype readings of review 2 (3.27 and 3.49) are inside the band before any refit, and a refit lowers them. The
  scikit-learn cell held fewer designs than `GLM` (2.33 against 2.48), so a refit that covers `GLM` should cover it. If the
  larger constant stays, 3.49 passes with almost no room; a miss goes to a plan revision, which is right. No finding.
- **D2 cells are valid.** `n_derivative_draws` defaults to 10, so its cells are 5, 20 and 10, above the minimum of 2. A
  Gaussian covariate refuses a learner that is not a `GLM`; the "refused setting" line covers it, and `SequentialIPW` with a
  modified policy. `interactions=2` at 20k rows, p 20 and p 10: `ipw` mechanism fits ran up to node 3 and node 4 without
  separation before the 2-minute limit. Later nodes and `gcomp` were not run. No finding.
- **Counts without a cell of their own.** Mechanism factors move only with the nodes, and panel bytes only with n and p. Each
  factor holds a few n-vectors and one `P x P` matrix, so the effect is small. No finding.
- **Part E's exemption** leaves no loose case. No finding.

## Remediation (plan rev 4)

| finding | answer | where |
| --- | --- | --- |
| S1 | adopted: per-phase traced peaks fit the constants, summed resident peaks give the worker term and the gate, and the fit fails when a constant has no reading of its own phase | 2.D2 |
| S2 | adopted: replicates run in every phase with a count above zero, and the counts are reported | 6 |
| T1 | adopted: existing rows are extended, and a study pending a rerun takes none | 6 |
| T2 | adopted: the permutation is inside each `GLM.fit` call | 4 |
| T3 | adopted: one new configuration each for `LTMLE` and `SDR` | 2.D1 |
