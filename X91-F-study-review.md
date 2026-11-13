# X91-F `survival-dr-tmle`: review of the study declaration before the declared run

Repo `/home/user/cleverly-tmle`, branch `claude/project-thread-9h4v0k` at `722e8a32`. Nothing in
the repo was edited. Scratch probes are in
`/tmp/claude-0/-home-user/26855295-e998-5545-aeb6-1f462fe95998/scratchpad/`.

## Verdict

One HIGH finding should be fixed before the 11-hour run. It takes a few lines and changes no
result. Four MEDIUM findings are about evidence quality, and each one becomes a rerun later if
it is left alone now. The law, the truths, the efficient SDs, the learners, the known-cell
declaration, the seeds and the primary and calibration sizes all check out.

## What I verified (no action)

| item | how | result |
| --- | --- | --- |
| truth `F_a(5)` | quadrature vs the design test's MC; re-derived (h depends on W only through s = -W1 + 2W2 ~ N(0,5)) | correct |
| efficient SD | separate check: the observed-data EIF evaluated row by row with the true nuisances, N = 2M, 4 seeds (not the conditional-variance formula the design test reuses) | obs: a1 0.6452 vs 0.6439–0.6452; a0 0.6980 vs 0.6952–0.6977; RD 0.8027 vs 0.7999–0.8027. trial: 0.6292/0.6510/0.7487 vs 0.6294/0.6515/0.7498. Agrees within MC noise; G(t) = (1-c)^(t-1) is right |
| "correct" learners | spy learner inside a real `SurvivalDRTMLE` fit | treatment design `[W1, W2]`; censoring `[W1, W2, A]`, per node, nodes 2–5 only (node 1 is held, so it is never fitted); hazard `[W1, W2, A]`, per node, nodes 1–5. Each is the true model's family (the per-node intercept absorbs 0.1t; censoring has zero A and t coefficients) |
| wrong / offset learners | same spy | `Columns(keep=(0,2))` = `[W1, A]`; `Columns(keep=(0,))` = `W1`; `Offset(column=1)` = W2 on both the retention and the hazard design; the censoring target is retention (mean 0.93) |
| known cell | `from_time_to_event` docstring and code (data.py ~1502, ~1680) plus a probe | `r_g` = P(still observed after g, given event-free and observed through g) = 1 - c(W), and it is mapped to node g + 1, which matches the law's "censored after the event check at g". The probe shows `known_mechanisms.censoring = (None, r1..r4)`, treatment declared at 0.5, no treatment or censoring learner fitted, `held_factors` = treatment plus every censoring node, `curve_terms = ('D_L',)` |
| seeds | all 73,500 declared seeds (primary 36k, property 19.2k, reported 2.8k, pilot 15.5k) | all distinct; SEED and RESAMPLING_SEED used by no other module |
| sizes | `pytest tests/unit/test_survival_dr_tmle_design.py` | 14 passed: primary 6,000 and calibration 3,600 reproduce from the committed pilot |
| property pipeline | `generate_property_artifacts(budget=12)` then `summarize_properties` | runs end to end, including the derived controls and both reported files (a smoke run skips the property phase, so this path had never run before) |
| reported cells | 3 reps of each of the 7 cells | no raise, including `insample_4k` and the 1k/4k slow cells that the pilot never ran |
| hazard pooling | LTMLE default | `"node"` on both engines, so the paired difference compares the same learners |

## HIGH

### H1. One recordable subject failure turns the gated run red, whatever the 1% failure bound says

- **Where.** `tests/studies/survival_dr_tmle.py:404` defines the `extra_artifacts` hook and the
  module defines no `account_failures`. The rule is in `tests/studies/evidence/failures.py:1242-1256`
  and in `docs/development/method-benchmarking.md:68` ("hooks" row).
- **Failure scenario.** One `LongitudinalError` (or another recordable error) in any of the
  36,000 primary fits makes `hook_accounting` write a `failures not accountable` row with
  `gate_passed=False`. That row joins the "failure accounting" gate in
  `tests/canonical/regenerate.py:_regenerate`, the record is `gated`, and the run raises at the
  end, after the full 11 hours. I reproduced it: one fake `LongitudinalError` record gives
  `red rows: 1`. `FAILURE_BOUND = 0.01` and `regenerate.py:46-47` ("a recordable fit failure,
  bounded by the failure bound") promise a tolerance this record does not have. The pilot lost
  0 of about 15.5k fits, so the chance is low but not zero. The fix is free.
- **Fix.** Add to the study module:

  ```python
  def account_failures(failures, artifacts):
      """Neither reported table is a verdict, so a lost fit enters no audit."""
      return evidence_failures.audits({}, missing={})
  ```

  (import `tests.studies.evidence.failures as evidence_failures`; `survival_ctmle.py:692` is
  the template). I checked that the stub produces 0 hook rows. It changes no result and no
  module list.

## MEDIUM

### M1. The slow cells are underpowered for the purpose the declaration gives them. Dropping their verdict is acceptable only with the doc statements below

- **Where.** `tests/studies/survival_dr_tmle_properties.py:90` (`SLOW_OFFSET = 4.0`), `:37`
  ("expected to grow with n"), `tests/studies/survival_dr_tmle_pilot.py:17-18` (the pilot sizes
  "whether the declared offset moves the arm risks by at least two standard deviations"), and
  `regenerate.py:43-45`.
- **Reading.** At 16k the pilot gives arm-risk bias/SD of −0.62/−0.60 (slow censoring) and
  +0.26/−0.00 (slow hazard). Design §10 required c "so that the predicted term/SD is at least 2 at
  n = 16,000". The pilot's own stated criterion fails and c was not raised. An n^{-1/3} term
  over an n^{-1/2} SD grows as n^{1/6}, a factor of 1.59 from 1k to 16k. At 400 reps (MC SE of
  bias/SD about 0.05) the expected 1k→16k change is about 0.22 for slow censoring (about 3 MC
  SE of the difference) and about 0.10 for slow hazard (about 1.4 SE). The slow-hazard "growth"
  that regenerate.py predicts will probably not be visible. No 1k or 4k slow pilot exists.
- **Failure scenario.** Nothing is gated, so the run is not void. But the cells are written into
  `reported-cells.csv` by the declared run, so a later change to c means rerunning the whole
  property phase, which is the declared run. A doc that reads "the slow cells show the predicted
  failure" would claim something that was neither predicted nor gated.
- **Fix, before the run.** Either (a) raise c to reach term/SD of about 2 at 16k (about 13 for
  slow censoring, about 30 for slow hazard by linear scaling; pilot it, because c = 30 is a
  logit shift of 3 per SD of W2 at 1k), or (b) keep c = 4. In that case, delete "expected to grow
  with n" from the properties docstring and regenerate.py, and fix the pilot docstring so it
  states that the 2-SD criterion was not met.
- **Judgment on the departure from design §10.**
  - *Dropping the law-P cells* is acceptable. All three were `reported` only. Law P is a
    reconstruction with open [confirm] items (K, τ, which score enters which nuisance), and
    the ℓ1 dictionary learner was never specified in code. No gated claim is lost.
  - *Turning the must-fail controls into reported cells with no predicted-term verdict* is
    acceptable only because these cells are now evidence for nothing. The claim they carried was
    the audit's: under a misspecified index the drift correction leaves a first-order term
    (4.5a rows 3 and 9), so slow nuisance rates break the interval. That claim no longer has
    simulation evidence.
  - **The docs must state:** (1) the slow and in-sample cells are descriptive, not controls,
    carry no verdict, and no predicted term was computed (the design's `_predict.py` was
    dropped); (2) the offset is c·n^{-1/3}·W2 with c = 4, and the measured bias/SD at 16k is
    well below the design's 2-SD target, so a small reading neither confirms nor refutes
    validity at slow rates; (3) the first-order-term limitation rests on the exact-law drift
    witness, check 5(b) in `tests/unit/test_survival_drtmle.py`, not on the study; (4) the page
    makes no claim that the method is valid when a nuisance converges slowly, and no claim that
    it fails then; (5) the paper's Section 6 simulation (law P, ℓ1 learners, d = 10) is not
    reproduced, so the evidence covers parametric GLM learners on the 2-covariate law L-S only;
    (6) the in-sample row stays reported (`n_folds=1` with gradient boosting read about −5 SD
    bias and coverage about 0.1 in a 12-rep smoke, so present it as the failure mode it is).
    The declaration commit should name the departure, because method-benchmarking.md forbids
    "dropping or relabelling a cell" after a verdict. Before any verdict it is allowed, but it
    must be stated.

### M2. The `known_*` risk-difference row is not a witness

- **Where.** `tests/studies/survival_dr_tmle.py` record (the `known_<n>` rows) and
  `regenerate.py:31-32`.
- **Reading.** On one N = 200k trial-law draw, the hazard-wrong plug-in is −3.7 and −3.6 SD (at
  the 16k scale) off for the arm risks, and only +0.03 SD off for the RD: the omitted W2 term
  cancels between randomized arms. The gated RD row of `known_*` would pass with the targeting
  step removed. This is the "contrasts can cancel" case the design already named.
- **Failure scenario.** No run failure. A doc that cites the green known-RD row as evidence for
  the held-factor rule would overclaim.
- **Fix.** Keep the row gated (it is a valid inference check), but have the docs attribute the
  held-factor claim (4.5a row 2) to the arm rows only. Optionally add a unit test, as ECE's
  `test_each_positive_cell_witnesses_targeting` does, that the arm plug-in gap is at least
  2 × 0.2 at 16k. Also state in the docs that row 2 is exact only while the `g_bounds` floor
  does not bind: `0.5·(1-c)^4 < 0.01` needs a censoring index z above about 4.2, roughly 0.2 rows
  per 16k sample. `drift-readings.csv` counts these as `fits_floored`.

### M3. `initial_estimate` is the targeted estimate, so the published targeting displacement is identically 0

- **Where.** `tests/studies/survival_dr_tmle.py:259` (`"initial_estimate": float(estimate.psi)`).
  `tests/studies/evidence/claims.py:168-211` publishes `max_targeting_displacement` and
  `median_targeting_displacement` from that column.
- **Failure scenario.** The measured table will show a displacement of 0.000 for a method whose
  hazard-wrong plug-in sits 4.6 SD from the truth. The value is written into
  `replicates.parquet`, so correcting it later means rerunning the primary phase.
- **Fix.** `tests.studies.canonical_point_survival_hazard.initial_estimates(result,
  law.ESTIMANDS)` works on a `SurvivalDRTMLE` result. Verified: initial 0.6500 vs targeted
  0.6281 on a known-cell fit. ECE's hazard scenario uses it already. Add that module (and what
  it imports) to `modules`. If you keep `psi`, the docs must say the displacement column is not
  measured for this study.

### M4. The robustness replicate count does not follow a stated shared rule, and it spends about 25% of the run on cells that do not need it

- **Where.** `tests/studies/survival_dr_tmle_properties.py:81` (`ROBUSTNESS_REPLICATES = 5_200`),
  `tests/unit/test_survival_dr_tmle_design.py:291-308`.
- **Reading.** The test checks only that each positive passes with probability > 0.98 at its
  pilot 80% bias bound, the ad hoc ECE threshold. At that threshold the smallest multiple of 200
  is **5,000** (0.9814), so 5,200 is not "the smallest". Under the X32b allocation
  (`family_share`, per-family pass 0.9918) it would be **5,800**. The family-wise pass at the
  bound is about 0.985 × 1.0 = 0.985, so the gate risk is acceptable. The cost is the problem: the
  control needs about 200 reps (gap 4.7 SD) and `mechanism_correct` about 1,000, yet all three
  cells run 5,200 at 16k. That is roughly 10k surplus fits at about 2.7 s each, about 7.5
  core-hours.
- **Fix.** State the rule in the properties docstring and in regenerate.py, and pin minimality in
  the test, either the 0.98 rule (then 5,000) or `property_bias_replicates` with `family_share`
  (then 5,800). Optionally let `_keys` take a count per cell. A count chosen after the pilot is
  allowed, but a count with no stated rule invites the question "why this number".

## LOW

- **L1.** The record leaves `nuisance_count` at its default of 2, but the calibration cell fits
  three nuisances (hazard, treatment, censoring), so `descriptions.cell` will print "both
  nuisances". Set `nuisance_count=3` (`survival_dr_tmle.py`, `STUDY`). This is display only, it
  is not in the manifest, and it can be changed after the run.
- **L2.** Design §10 promised a non-H1 unit test on L-S ("pinned by a unit test as
  `test_drtmle_h1_symmetry.py` does"). None exists (`grep` finds no unit test importing
  `survival_dr_tmle_law` besides the design test). Add it; it does not touch results.
- **L3.** Fits where the drift loop hit `max_iter` without converging enter gated rows silently,
  because warnings are ignored at `survival_dr_tmle.py` `_replicate` and
  `properties.py:246, 377`. Only `converged_share` is reported. That is fine as declared, but the
  docs must quote `converged_share` and the red-cell list should say what a share below 1 means.
  The pilot did not record convergence (the probes converged in 6 iterations).
- **L4.** `reported-cells.csv` has no MC SE column, which design §10 asked for. The docs can
  derive it from `reported-replicates.csv` without a rerun (bias/SD SE ≈ 1/√fits).
- **L5.** The `outcome_correct` positive read a pilot bias/SD of −0.086 (and −0.32 ± 0.28 on one
  N = 200k draw at the 16k scale). It is inside the margin, but red-cell reading 3 calls any red
  positive a "defect suspect". A red here could be a finite-sample bias with g wrong. The route
  for that case should be pre-declared, as it is for `both_1k`.

## Things that will not void the run

No collision; no truth, SD or learner error; every gated row and property cell has a verdict
that can fail (the derived controls leave the band with probability > 0.999; the both-wrong
control sits 4.7 SD out, and the positives sit near 0 against a 0.2 margin). Nothing that
should be ungated is judged: hazard `LTMLE`, the paired difference, the drift readings and the
reported cells carry no gate. The only run-voiding path I found is H1. A crash in the property
phase was a risk, because a smoke run skips that phase. The budget-12 run above clears it.

## Response (cleverly-tmle d3b2f139)

- H1: fixed. `account_failures` returns `audits({}, missing={})`; a recordable failure counts only against the 1% bound.
- M1: kept c = 4 and removed the growth prediction. The six statements are in `regenerate.py` (reported cells descriptive, no predicted term, c = 4 under 2 SD, check 5(b) is the only first-order evidence, Díaz Section 6 not reproduced, in-sample cell is a failure mode) and the commit names the departure. They move to the method-evidence page at registration.
- M2: `regenerate.py` now rests row 2 on the arm rows and states the `g_bounds` condition. The page will do the same.
- M3: fixed. `initial_estimates` is inlined in the study module (no new module dependencies); smoke shows a nonzero displacement.
- M4: rule stated (smallest multiple of 400 clearing every positive at > 0.98; outcome_correct sets it, 4,800 reads 0.977) and pinned in the design test. Per-cell sizing skipped: about 7.5 core-hours, not worth a second count path.
- L1: nuisance_count = 3. L3: the page will quote converged_share. L5: route declared. L2, L4: deferred to registration.
