# X151 findings review 1

Reviewer: independent findings reviewer (Opus, medium), 2026-12-07. Plans head `ead5e0e3`. Library: cleverly-tmle `7fec4e78` (clean worktree `/tmp/claude-0/cleverly-main`, imported through `PYTHONPATH`; the venv's editable install points at another commit, so `python -I` must not be used). Review probes: [review-probes/](review-probes/). The row thread reran `keep.py` and confirmed R1; it is still present on cleverly-tmle main (no `engine_fit`/`not_kept` in `two_phase.py`).

## Reproduction

| finding | rerun at `7fec4e78` | result |
| --- | --- | --- |
| F1 | `studies/S1-cluster-mass/result.md` | matches (0.890, 0.779, 0.470, 0.863; SE ratios 0.84, 0.69, 0.35, 0.81; G1 fires) |
| F2 | `p09` | identical (JK1-as-BRR SE 0.0104, `supported`) |
| F3 | not rerun | D1 pilots; minor, conservative |
| F4 | `fixes/F1/d1/result/d1_select-output.txt` | `iid_mix6` ATT 0.748 (0.730, 0.766), ratio 0.653; `attc_giant0.3` 0.692, 0.563 (lines 267, 364) |
| F5 | same | `iid_mix6` ATE 0.914 (0.902, 0.925), EY1 0.919, EY0 0.930 (lines 264-266); `mix30` and no-id reruns uncommitted |
| F6 | same | rows present (lines 295-347) |
| F7, F8, F9, F10 | `p12`, `p15`, `p13`, `p14`, `p10` | identical |
| also | `p01`, `p02`, `p06` | identical |

Root-cause lines checked (`inference/cluster.py:136-166`, `two_phase.py:110-113, 664-665, 1010-1011, 1274-1279, 1853-1857`, `tmle.py:6530-6543`, `crossfit.py:1378`, `causal_data.py:684,694,695`, `frames.py:183`, `drtmle.py:1919-1929`, `_support.py:2798-2805`, `replicates.py:248-250,576,714`): correct. No duplicate of another row's finding: F1 confirms X150-F5 (linked both ways); the text-cast and availability items went to X147-F6 and X147-F8.

## Findings

### R1 (major, crash) `keep_learners=True` crashes two-phase and case-control fits and withholds a refit interval

- Coverage C2 reasoned this away ("the design code adds no parallel or chunked path"); the design code fits copies of the estimator.
- Observed (`review-probes/keep.py`): two-phase in sample and cross-fitted, and case-control, raise `KeepingError: a TMLE drew nuisances inside another estimator's fit that keeps its learners, without engine_fit or not_kept: this is a defect in cleverly`. JK1 `replicate_variance="refit"`: all 32 refits fail with the same error, `.std_error` raises the refit-failure refusal (SE 0.0199 with `keep_learners=False`). Promise: "Keeping changes no reported number".
- Root cause: `two_phase.py:1164` (`_design_engine`), `_fit_single` at `:1602`, `:1679`, case-control `:1974-1976`, run a copied estimator inside the kept frame (`learners/_keeping.py:314-318`) without `engine_fit`/`not_kept`; `tmle.py:4712-4727` lacks the `not_kept(...)` that the cluster jackknife has at `:4634`.
- Fix: design passes under `engine_fit`, replicate refits under `not_kept`; regression test per design and route that `keep_learners=True` reproduces the numbers bit for bit. `tmle.py` is X150's hot file.

### R2 (blocker by the scale, label) Two-phase with non-constant user `weights=` reads `supported` without evidence

- `review-probes/tpw.py`: label `supported`, row `T-two-phase-tmle.case-cohort.declared`; the row's limits (`_support_rows.py:4480-4511`) and the study's augmented arms (`tests/studies/_two_phase_tmle_law.py:440-450`) have no user weights.
- Root cause: `_support.py:724-735` returns `"two_phase"` before reading `data.is_weighted`.
- No wrong number seen: 150-rep smoke (`tpw_mc.py`, n = 3,000, lognormal(0, 0.8) weights) covers 0.987, mean z -0.03. W2 does not carry over (psi 0.2051 weighted vs 0.2198 duplicated; phase-one regression and tilt unweighted, `two_phase.py:1263, 1525-1528`): consistent, but the docs should not imply the duplication identity.
- Fix: user weighting in the two-phase key so the fit reads `experimental` until a weighted arm is registered; witness test. If X182 rules weights are not an evidence axis, this becomes a docs item.

### R3 (minor, api) A declared sampling probability is clipped silently

- `fit_two_phase` clips a declared π to `[5/(sqrt(n) log n), 1-1e-6]` (`two_phase.py:1660`); stated in the technical reference (`point-treatment-tmle.md:662-666`), absent from the user guide, and opposite to the declared-mechanism policy (`data-design.md:142-143`, refuse a bound that moves a declared value).
- `review-probes/clip2.py` (n = 2,000, π = 0.012 vs bound 0.0147, 30 seeds): about 22% of non-certain rows moved, no warning, label `supported` "The sampling probability is declared"; psi moves median 0.13 SE, max 2.1 SE vs `sampling_bounds=0.005`; no bias either way; 1 of 30 seeds fails the tilt when the declaration is honoured.
- A declared π = 1 without `certain=` gets `UPPER_BOUND_REFUSAL` ("The fitted sampling probability reached 1", `two_phase.py:843-844`).
- Fix: refuse or warn (column, count, `sampling_bounds=`) on the declared route; user-guide sentence; own text for the declared π = 1 case. Minors PR.

### R4 (severity) F5 and F6 use different bars

- F5 blocker: `mix6` ATE 0.914 (0.902, 0.925), EY1 0.919 (0.907, 0.929), not below S1's 0.90 G1 rule nor the 0.92 floor; `mix30` 0.904 uncommitted.
- F6 minor: `ct_equal40` EY0 0.925 (0.914, 0.936), EY1 0.932 (0.921, 0.942) are `supported` and fail F5's bar.
- State one bar in both and align: either F6's `ct_equal40` EY0/EY1 is a blocker too, or F5 is "major pending D2 `iid_mix30` at R = 4,000". F5 should also say whether a positivity or concentrated-weight warning fires on `mix6`, and its location should name the point influence-curve variance at high-leverage rows (X150's module) rather than `cluster.py`.

### R5 (minor, coverage)

1. `promises.md` still says "in progress" with K2, K3, P5, R5, R6 "to do"; point each at its verdict.
2. Path agreement: `n_jobs` 1 vs 4 is bit-identical (two-phase declared and fitted, JK1 refit and linearized; this review); `keep_learners` is R1; `max_memory_bytes=` is refused on every point `TMLE` (not design-specific; for X150).
3. C6/R5: the R0 refit route was unmeasured. `review-probes/refit.py 100000 100 100` (JK1, 100 reps, GLM, in sample): 122.9 s, peak RSS 1.05 GB, `planned_fits` "at most 303", SE 0.00652 vs 0.00649 linearized: pass; add to the X136 evidence. The BRR R0 cell ran 2 folds (F9); note it.
4. C3: two-phase with user weights unchecked (R2).
5. F3-F6 use class `inference`, not in the README's list; use `correctness` (and `label` for F4, F5).

## Verdicts on filed findings

| finding | verdict |
| --- | --- |
| F1 | confirmed; blocker; root cause right |
| F2 | confirmed at `7fec4e78`; blocker; fixed in #1012 |
| F3 | minor correct; class fix |
| F4 | major correct (wrong interval under `experimental`) |
| F5 | numbers confirmed; bar to state and align (R4) |
| F6 | numbers confirmed; may be blocker by F5's bar (R4) |
| F7-F10 | confirmed; minor correct |

## Verdict

**Not clean.** R1 (major) and R2 (blocker by the scale, pending X182 on the weights axis) need fix-table entries; R3 joins the minors PR; R4 needs F5/F6 aligned; R5 is bookkeeping. Review 2 checks only R1/R2's filings and the F5/F6 alignment.

## Remediation (2026-12-07)

| finding | what was done |
| --- | --- |
| R1 | Filed [X151-F11](../../external-review/library-audit-2026-12-06/findings/X151-F11.md) (major, crash), `keep.py` rerun at `7fec4e78`, root cause `two_phase.py:1164, 1602, 1679, 1974-1976`, `tmle.py:4712-4727` against `:4634`, guard `learners/_keeping.py:314-318`; TRACKER fix table rank 5, owner X151, closes on bit-identical regression tests merged. Coverage C2 row replaced. |
| R2 | Filed [X151-F12](../../external-review/library-audit-2026-12-06/findings/X151-F12.md) (blocker by the scale's "`supported` with no registered evidence", class label), `tpw.py` rerun; becomes a docs item if X182 rules weights are not an evidence axis. TRACKER rank 3c, owner X151, depends on X182's ruling. Coverage C3 and C5 rows added. |
| R3 | Filed [X151-F13](../../external-review/library-audit-2026-12-06/findings/X151-F13.md) (minor, api), `two_phase.py:1659-1660`, `:843-844`, `:188-191`; minors PR. |
| R4 | One coverage bar stated in F5 and F6: a `supported` interval fails when, in a declared study, the lower end of its exact 99% coverage interval is below the 0.92 floor of `guide/studies.md`, whatever the SE ratio. F5 stays blocker (`mix6` ATE, EY1, EY0 lower ends 0.902, 0.907, 0.919); F6 raised to blocker on `ct_equal40` EY0 (0.914) alone, EY1 (0.921) reading conservative; F6 joins TRACKER row 1b. F5's root cause moved to the point influence-curve variance at high-leverage rows (X150's `tmle.py`, `targets/builtin.py`); new probe `probes/p16_mix6_warnings.py`: a `PositivityWarning` on `g_n` truncation fires in 11 of 20 `mix6` draws, no concentrated-weight warning; both findings note that D2 measures their cells at R = 4,000. F5 and F6 also note that D1's cells request `att` and so store `experimental`; the request without `att` reads `supported` (checked). |
| R5 | `promises.md`: a verdict column on every promise, status complete. Classes: F3 `correctness`, F4 `correctness, label, docs`, F5 and F6 `correctness, label`. `external-review/library-audit-2026-12-06/evidence/X136/audit-evidence-X151.md`: refit-route section (122.9 s, 1.05 GB, at most 303 planned fits) and the BRR 2-fold note. `coverage.md`: `n_jobs` bit-identical, `keep_learners` to F11, `max_memory_bytes` to X150, weighted two-phase to F12, declared clip to F13, R5 refit cost. |
