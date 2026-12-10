# X171 findings review 1

2026-12-10, Opus 5.5 medium, fresh subagent. It reran the major repros at reduced size, read the code
for every claim, deduped against the findings index and read coverage.md and the fix plan rev 1.
Scratch `/tmp/x171-review/` (deleted at row close). Remediation: section "Remediation" below.

## Verdicts

- **F5 (time) major, confirmed.** ct n = 2,000: 334.2 s wall, peak 2,153 MB (audit 326 to 368 s,
  2,154 MB), estimates bit-equal to `ct2000_j1.json`. ct n = 1,000: 179.5 s (inflated by the
  concurrent smoke), peak 751 MB. Extrapolation arithmetic checks (exponent 2.09; 6.2 h at 16k,
  1.6 days at 40k, 10.1 days at 100k; the 4 h line at n about 12,870). Correction: an INFO log at
  `longitudinal.py:1937-1948` already prints "about N walked cells per pass ... at 5 us a cell"
  before the learners. It is hidden by default, ignores the pass count, does not come from
  `planned_fits` and names no cheaper option, so the README rule is still unmet.
- **F6 (memory) major, confirmed.** `_memory.py:877-910` budget = 0.75 x available / 1.15 = 0.652 of
  free memory; `check_longitudinal_memory` compares only the streamed peak; `resident_count`
  (`_memory.py:1108`, `engine.py:2633`) uses the same default. 9.8 GB on a 15 GiB machine, above
  3 GB; above 12 GB only with more than 18.4 GB free, so major, not blocker. The 8-copies rule also
  trips by n = 4,000 (whole walk 7.6 GB). n = 2,000 guard as the audit (streamed 161 MB, whole
  1,982 MB, kept block 5.83 MB, 91 blocks). 400 MB budget: peak 522 MB (0.24x), 478 s (1.43x),
  24 estimates bit-equal.
- **Dedupe:** neither duplicates X163-F10, X138, X168-F5, X137, X156-F7 or X170.
- **F1, F2, F4 confirmed** (ValueErrors at `longitudinal.py:493, 719, 721, 723, 730, 1273, 1282`;
  no provenance on `longitudinal_result.py` against `result.py:1631`; TR line 223 against the
  prose and `longitudinal_result.py:1016-1018`).
- **F3 confirmed with a slip:** P29 and coverage C7 say `ContinuousSurvivalTMLE` takes `regimens=`;
  it takes no regimen keyword. Wording fix only.

## Guard-only readings (about 12.9 GB available; stopped before any learner)

| n | p | streamed | whole | default resident |
| --- | --- | --- | --- | --- |
| 1,000 | 3 | 92 MB | 538 MB | whole |
| 4,000 | 3 | 243 MB | 7.6 GB | whole |
| 20k | 3 | 298 MB | 191 GB | 1,491 of 10,000 blocks, 8.5 GB |
| 100k | 3 | 680 MB | 4.7 TB | 569 of 100,000 blocks, 8.4 GB |
| 100k | 100 | 2,816 MB (nuisance phase is the floor) | | 398 kept, 8.2 GB |
| 300k | 100 | 8,493 MB (nuisance phase) | | 0 kept |

At R0 the blocks are single rows; the default cache keeps under 1% of them.

## Coverage gaps

- **G1 (possible new major):** no p ladder. At R0 p = 100 the guard's nuisance phase is 2.8 GB, a floor
  no budget lowers, about 28 GB at 1M x 100 (past 8 GB). Run a nuisance-only cell at p = 100.
- **G2:** the nonzero-witness item reads "pass by reading" without naming the tests.
- **G3:** no verdict line for: TMLE vs one-step ladder, regime-swap symmetry, dotted column names,
  no events, a regime no unit follows, a treatment level missing from a fold, global state, X145
  fuzzer and label cross-check, administrative censoring at the horizon.
- **G4:** timings are single runs, not warm medians of 3; moves no verdict.

## Plan findings (rows/X171/fixes/F5/plan.md rev 1)

- **R1 (major):** the block-size lever cannot work at R0 (blocks already one row; at p = 100 the
  floor is the nuisance phase). Budget = max(streamed, min(share x free, ceiling)); never refuse on
  the ceiling; A3 reads the phase terms; the nuisance floor goes to G1.
- **R2 (major):** the cost line divides by `os.cpu_count()`, but the walk runs on `est.n_jobs`
  (default 1; `longitudinal.py:751, 1579, 1706`) and gains 1.2x at 4 jobs: about 4x optimistic.
  Price the walk at its measured parallelism.
- **R3 (major):** one constant per cell ignores the kept-block share (calibration cells keep 76 to
  100%, R0 about 0%, streaming 1.43x) and the data-dependent pass count. Model cells x passes x
  (a + b (1 - kept share)); calibrate with forced streamed budgets; hold out a streamed cell; print
  an "extrapolated" range; replace the INFO log's 5 us.
- **R4 (major, statistical):** the merge rule writes visit L/A onto the event row, against the
  engine's tie order (death, then visit, then censoring; `_longitudinal_data.py:1-60`) and the law
  (`continuous_time_longitudinal_law.py:319`). Specify: ceiling binning with a tolerance; collapse
  zero-length runs into the next row carrying last values; an event cell keeps the start-of-cell
  state and drops its visits, counted; a censoring cell records the visit then censoring;
  witnesses with mutation controls.
- **R5 (major, statistical):** coarsening is an O(h) approximation (censoring moves after events,
  a treatment lag). Off-grid horizons silently change the estimand: refuse them, document the
  conventions, measure the gap at h = 1 on `sample_ct` against `TRUTHS["ct"]`, add a label limit.
- **R6 (major):** refusing on disagreeing treatment within a cell fires at R0 (about 7% of units
  have two visits in some day). Take the last decision's treatment, report the count, refuse only
  under `strict=True`; specify `decision=` merging. The two-cause and first-row refusals cannot
  trigger: drop them.
- **R7 (minor):** `plan()` (`longitudinal.py:1759`, memory check deferred at 1881) builds neither the
  grid nor the memory step `run()` builds at 1891-1934: share one method.
- **R8 (minor):** X138 coordination: the walk check runs for any learner, one combined
  `CostWarning`; the walk row stays out of fit counts (own field); route edits through owners
  (X147 `_planned_fits.py`; X170 `_memory.py`, `_chunked.py`).
- **R9 (minor):** the `ContinuousSurvivalTMLE` side effect needs a bit-equality test and a time
  measurement; tell X170.
- **R10 (minor):** the warning prices the resolution it suggests (M from unique ceil(t/h)).

## Remediation

Done by the row thread on 2026-12-10, before the plans PR.

- Verdict corrections: F3's coverage and P29 wording now say `ContinuousSurvivalTMLE` takes no
  regimen keyword (the mismatch is with `LTMLE`, `StructuralNestedMean`, `CausalStudy`). F5 now
  records the existing INFO log (`longitudinal.py:1937-1948`) and why it is not the cost
  statement.
- R1 to R10: fix plan rev 2 (`fixes/F5/plan.md`) answers each one. R1 a ceiling budget
  `max(streamed, min(0.75 x free, 2 GiB))` through a shared `default_budget` helper, never refusing
  on the ceiling; R2 the walk priced at the measured `n_jobs` speedup; R3 the cost model
  `cells x passes x (a + b (1 - kept share))` calibrated with forced zero-kept cells, a held-out
  streamed cell, an "extrapolated" range, the INFO log replaced; R4 to R6 the coarsen helper's
  rules (ceil binning with tolerance, zero-length runs collapsed, event cells keep the
  start-of-cell state and drop their visits, censoring cells keep the visit, last decision wins
  with a count, `strict=True` refuses, off-grid horizons refused, the O(h) gap measured at h = 1
  and 0.5 against `TRUTHS["ct"]`); R7 one preflight shared by `plan()` and `run()`; R8 one combined
  `CostWarning`, a `walk` field outside the fit counts, edits routed through X147/X170 owners;
  R9 a bit-equality test and a time cell for `ContinuousSurvivalTMLE`, X170 told; R10 the warning
  prices the resolution it suggests.
- G1: probe `p14_nuisance_phase.py` measures the nuisance phase alone at p = 100; result and
  verdict in coverage.md C6: about 9.1 person-period frame copies, about 18 GB at 1M x 100, filed as **X171-F8**.
- G2: coverage names the mutation tests (`test_visit_term`, `test_covariate_term`,
  `test_death_terms`).
- G3: probe `p15_edges_symmetry.py` gives each listed item a verdict line (C2, C3); the ladder
  and fuzzer items are n/a with reasons. Arm relabeling differed by 0.00175 and was rerun with
  tight solver tolerances (`p16_relabel_tol.py`): the difference grew (0.0048), so it is not tolerance; `p17_relabel_trace.py` traced it to the baseline 0 filler for the previous treatment in the window, filed as **X171-F7**.
- G4: kept as noted; no verdict sits near a line.
