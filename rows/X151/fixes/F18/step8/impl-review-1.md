# X151-F18 and X151-F5 0.2.12: implementation review 1 (the merged change, before the PR)

2026-12-22. Read-only review of cleverly-tmle `fce36a9b..0d99f0708cb29cd344fc5cd0d58c24dec888008a`
(35 commits, 73 files, branch `claude/x151-f5-v0212`), against F18 `plan.md` rev 5, F5 0.2.12
`plan.md` rev 4.1 and the step 6 declaration. Paths are relative to the cleverly-tmle root and line
numbers are at `0d99f070`.

## Verdict

**Do not open the PR yet: one blocker.** On a cross-fitted two-phase fit the calibrated propensity
moves the point estimate. The fix is small and I tried it.

**The running study is not affected.** No finding changes a number in any registered cell. No cell
is two-phase, stratified, a regime or a composition, or a missingness tilt.

Counts: 1 blocker, 1 major, 10 minor.

| id | rating | finding | changes a running-study number? |
| --- | --- | --- | --- |
| B-1 | blocker | R1s moves psi on cross-fitted two-phase fits | no |
| M-1 | major | sparse-arm counts of regimes and compositions ignore baseline strata | no |
| m-1 | minor | the missingness tilt aligns a stratified curve over the whole sample | no |
| m-2 | minor | `propensity_calibration` is dropped on repeated, stratum and two-phase estimates | no |
| m-3 | minor | the fit-level "auto does not clip" wiring has no failing test | no |
| m-4 | minor | a witness floor was lowered twice with a figure that does not reproduce | no |
| m-5 | minor | the record test is red with no owner in the code | no |
| m-6 | minor | the few-cluster xfails now hide a passing assertion and name the wrong run | no |
| m-7 | minor | fixtures without a reason, and one that hid B-1's area | no |
| m-8 | minor | `calibrate_propensity` accepts any value | no |
| m-9 | minor | stale comments and docs | no |
| m-10 | minor | review and card ids in `src/` | no |

## What had been reviewed before

I checked rather than assumed.

- F5 implementation reviews 1 and 2 cover `8e45c131..04197336`.
- `4230203c`, `0492aac8` and `96d25cc5` had no review. Design reviews 1 and 2 of step 6 cover the
  study, not `src/`.
- **The F18 library commits `8b6e4b75..8e45c131` (R1s itself) had no implementation review that I
  could find** in `rows/X151` on plans `main` or on the `claude/x151-f18-*` branches I listed. F18
  has three plan reviews and two design reviews. This is more than the two commits expected.

I reviewed all of these here. `0492aac8` and `96d25cc5` are correct, apart from m-6 and m-9.

## Blocker

### B-1. R1s moves the point estimate of a cross-fitted two-phase fit

**Where.** `src/cleverly/estimators/two_phase.py:1772-1788` (`fit_two_phase`, with `_first_pass`
at 1659).

**Cause (read in the code, confirmed by the fix below).** The first pass is a full TMLE fit. Its
influence curves become the targets of the phase-one regressions, and those regressions build the
sampling tilt. The tilted probabilities then weight the second pass, which gives psi. The first
pass runs with `calibrate_propensity=True`, so its calibrated curves reach the weights and psi.
This breaks R1s's contract ("the point estimate is unchanged", the `calibrate_propensity`
docstring and `docs/technical-reference/inference.md`) and the new invariant in
`docs/architecture-invariants.md` ("Never feed the calibrated values to targeting").

**Observed.** `tests/unit/test_two_phase.py`'s `_glm(cross_fit=True, n_folds=3)` fit on
`law.cohort(2000, seed)`, setting on minus setting off:

| seed | estimand | psi on - psi off | in standard errors |
| --- | --- | --- | --- |
| 5 | ATE / EY1 / ATT | 1.60e-4 / 8.2e-5 / 1.58e-4 | 0.004 / 0.004 / 0.004 |
| 6 | ATE / EY1 / ATT | 5.8e-5 / 2.44e-4 / -3.70e-4 | 0.002 / 0.011 / -0.010 |
| 7 | ATE / EY1 / ATT | 1.42e-3 / 7.8e-4 / 1.29e-3 | 0.040 / 0.041 / 0.035 |

- Repeating a fit gives a difference of exactly 0.
- psi with the setting off equals the merge base's psi. So the branch moves psi on a default fit.
- In-sample fits differ by at most 3.3e-10.

**Reproduction.**

```python
import tests.unit.test_two_phase as t
def fit(on):
    return t._glm(cross_fit=True, n_folds=3, calibrate_propensity=on,
                  estimands=("ate", "ey1", "att")).fit(t.law.cohort(2000, 7), **t._design()).single()
fit(True)["ate"].psi - fit(False)["ate"].psi   # 0.00142
```

**Fix I tried.** Run only the first pass with calibration off, through a copy of the engine. psi
then equals the setting-off psi exactly on all nine readings, and the second pass still calibrates
its variance. Add an exact psi-invariance test for a cross-fitted two-phase fit.

**Effect on studies.** None on the running one. The `two_phase_tmle*` studies belong to the later
library-wide re-run. Fix this before that re-run, or their records will hold moved estimates.

## Major

### M-1. Sparse-arm counts of regimes and compositions ignore baseline strata

**Where.** `src/cleverly/estimators/_arm_leverage.py`: `composition_count` (559) and
`regime_counts` (630) count over every row. `arm_counts` scopes each stratum's own rows (463).

F5 plan 2.1 reads the count of the rows an estimate divides by. A stratum estimate divides by its
stratum's rows only.

**Observed:**

- **IPSI, in sample.** n = 3,000, stratum S=1 has 347 rows and 12 treated, `odds x2`.
  `ey_ipsi[odds x2][S=1]` ships `influence_curve`, **supported** (row T15). Its count in the
  stratum is 12 against a floor of 160. The whole-sample count is 687.
- **Learned rule**, `cv_evaluation=True, n_folds=2`, three seeds. `ey_learned_rule[...][S=1]` ships
  **supported** (T41) at stratum counts of 11.8, 8.8 and 7.9 against a floor of 20. The
  whole-sample counts are 1,073 to 1,277.
- **Static regimes**, n = 1,500. `ey_regime[always 1][S=1]` takes no factor and no label. The same
  mean asked for as an arm, `ey[1][S=1]`, reads count 18, factor 1.118 and `sparse_arm_plugin`.

**Inferred, not run.** The stratified MSM rows (T16, T17, T35, T57) take the same path.

The merge base also shipped these unlabelled, so this is a gap in the new rule, not a regression.
It leaves "supported" on intervals from about 10 effective rows. Scope the counts by stratum as
`arm_counts` does, or refuse to call these supported and say so in `inference.md`, which does not
mention it now.

## Minor

**m-1. The tilt aligns a stratified curve over the whole sample.**
`src/cleverly/sensitivity/_tilt_targeting.py:685` and `:818`. The fit aligns within each stratum
(`_alignment_groups`, `tmle.py:682`). Observed on a stratified missing-outcome fit as gamma goes to
0: the standard error jumps from .03100944 to .03101013 (`ey[1]`), .03308473 to .03308389 (ATE) and
.02644938 to .02645010 (ATT). With calibration off it is continuous to 1e-9. The size is about
2e-5 relative, but the comment "as the fit reads it" and the docs' "at gamma = 0 it reproduces the
reported interval" are then not true just off 0.

**m-2. The diagnostics disappear on some calibrated fits.** `ParameterEstimate`'s docstring says
`propensity_calibration=None` means no calibration. Observed: it is `None` on `repeats > 1` fits, on
stratum estimates and on two-phase fits (`two_phase.py:1405`, `_rebuilt`), all of which calibrate.
So `to_frame()` lacks `propensity_calibration_shift` there. No standard error changes.

**m-3. No failing test for "auto does not clip" on a fit.** `tmle.py`, `_variance_mechanism`,
`mean_bounds=None if auto_mean else mean_bounds`. I replaced this with the clipping form and the
four calibration and leverage modules stayed green (162 passed). `test_propensity_calibration.py`
tests the rule only by calling `variance_mechanism` directly. The code is right, and the wiring
matters: clipping changes the EY1 standard error by 2.1% on one private draw of the scale law and
by 8.5% on a small two-group law (low propensity 0.0065, n = 8,000). I did not run this mutation
against the rest of the suite.

**m-4. A witness floor was lowered twice.** `tests/unit/test_drtmle_crossfit.py:385-391`. It went
from absolute 1e-5 to relative 1e-4 (`4aea2e84`) to relative 1e-5 (`8dd5dca4`), each set beside a
reading, with no review or note. The comment says the gap is about 4.3e-5. At the head I read
2.0e-2 (`ey1`) and 1.4e-3 (`ey0`) with scikit-learn 1.9.1. The old absolute floor does fail on
`ey0` (9.30e-6), so a relative form is needed, but 1e-3 would pass. The witness still sits far above
the 1e-12 equality, so it is weaker, not empty.

**m-5. A red test with no owner in the code.**
`test_sparse_arm_support.py::test_the_committed_record_passes_every_gate_at_the_library_pins` fails
(record kappa 2.4207, pin 0). This is expected until step 7's record lands, and only the plans say
so. Land the record in the PR, or mark the test as a strict expected failure owned by X151-F5.
From reading, `test_the_registered_summary_differs_only_in_the_amended_control` and
`test_the_readings_the_docs_quote_are_the_records` will also need rewriting with the new record:
they read the old amended summary and `wrong_arm["coverage"]`, which revision F18 moves under
`newly_supported`.

**m-6. The two few-cluster xfails.** `test_few_cluster_arm_means_design.py:684` and
`test_few_cluster_floor_stacked_design.py:289`. Both are strict and name X151-F5, and the merge base
already had both. Two problems:

- The assertion that now fails comes first (exact bounds, 1.48 SD, needs above 10). The one the
  test is named for (declared bounds, 2.32 SD, needs under 3) passes and is never reached. A
  regression there would look like the expected failure. Split it out as a live check.
- "Re-chosen with the step 7 regeneration" names the wrong run. Step 7 regenerates only
  `sparse-arm-support`.

**m-7. Fixtures without a stated reason.** `without_propensity_calibration` has no reason beside it
in `test_two_phase.py` (`TestExactLaw`), `test_ctmle.py`, `test_ctmle_candidate_sequences.py`,
`test_registry.py`, `test_marginal_reference_and_default.py`, `test_small_sample_reference.py` and
`test_drtmle_missing_multi_arm.py`. The two-phase one matters: no two-phase test compares the
setting on and off, which is why B-1 went unseen.

**m-8. `TMLE(calibrate_propensity=...)` is not checked** (`tmle.py:2111`). `"no"`, `None`, `0` and
`1` are all accepted, and `"no"` calibrates. `Inference` does check it.

**m-9. Stale text.**

- `_inference_status.py:304`, k = 20 is "provisional until F5's 0.2.12 multiplier re-reads it".
  That re-read has happened.
- `inference.md` says the shape, kappa, scope and floors "are re-selected for release 0.2.12 ...
  Until then". They are selected.
- `inference.md` says compositions are labelled under `ARM_SUPPORT_FLOOR`. An in-sample fit reads
  160, as the code does.
- `docs/roadmap.md` F44 says the correction "is derived to first order in 1/c". The shipped factor
  is not.
- The n = 8,000 paragraph and the study paragraphs still quote revision 5.2's record. Step 8 already
  plans to update them.

**m-10. Names that need the row's history.** `src/` cites "review 1, m3", "review 1, S1",
"review 2, NM1", "card O-6", "I11", "D5", "D7", "K0", "T" and "K1" in `_arm_leverage.py`,
`_propensity_calibration.py`, `influence.py`, `tmle.py`, `_support.py` and
`longitudinal/estimator.py`. Keep the reason and drop the id. I found no dead code and no leftover
debugging. `CLUSTER_ARM_SHAPE` and the first-order branch have no effect at the shipped constants
and are documented as kept for replay.

**From reading only, not reproduced:**

- `with_arm_leverage` (`_arm_leverage.py:885`) skips an estimate with a non-finite count without a
  label, while `label_sparse_arms` labels one.
- `shared_leverage` (`influence.py:3277`) falls back to unit weights at the smallest count when an
  input has no arm pieces. On a weighted fit that could give a smaller factor.

## What passed

**The point estimate.** The setting on and off gives a difference of exactly 0 on: binary
cross-fitted and in sample, a numeric bound, weights, clusters, strata and their combinations,
missing outcomes, `cv_evaluation`, fold targeting, `repeats=3`, target weights, one-step targeting,
three arms (also clustered, weighted, and missing), attributable measures, the jackknife,
case-control weights (with and without a prevalence error), and `DRTMLE` (plain, strata, weights with clusters, missing outcome in sample). Two-phase is the only
failure (B-1).

**The formulas.**

- An independent plain implementation of F18 plan 4.1 matches `calibrate` on 400 random cases with
  ties, weights, zero weights, clusters and k from 0 to 20.
- An independent rebuild of the calibrated curve, the alignment, the factor and the contrast shares
  matches the shipped standard error and multiplier to about 1e-15 for EY1, EY0, ATE, ATT and ATC,
  unweighted and weighted. I did not rebuild the clustered factor.
- The truncation curve at the fit's own bound reproduces the fitted standard error.

**The recorded shift.** On a clustered fit the recorded `shift` equals the ratio of the two fits'
variances with the factor divided out, exactly for EY1 and the ATE, which are what the study's
`uncal` and `bare` controls read. For the ATT it differs by 6e-6 relative. I did not trace why.

**Applied once, where intended.** `CTMLE` and `AdaptiveIPTW` give the same numbers with the setting
on and off. `RieszTMLE` I read only. `DRTMLE` calibrates once, and not with a missing outcome, as
planned. A saved and reloaded fit keeps its standard errors and calibration record.

**The study code.** The new cells, paired seeds, control patches, derived intervals and sizing read
as the declaration says. I found no bug in them.

## Shared-test edits

"Needed" means the test would otherwise compare a calibrated or corrected curve with a raw one. No
coverage bar, tolerance or floor was lowered except m-4.

| edit | needed? | weaker? |
| --- | --- | --- |
| Calibration off: `arm_indexed_stacked_mar`, `cluster_jackknife`, `cluster_ratio_variance`, `known_treatment_mechanism`, `regimes`, `riesz_parity`, `stopping_rule_report`, `stratified_influence_exact`, `stratified_targets`, `_stratified_alternating_support`, `composite_missing_data`, `canonical_stratified_tmle` (new option, default unchanged) | yes: hand rebuilds, golden numbers, or parity with an engine that reads the raw propensity | no; most give the reason |
| The same with no reason: the seven in m-7 | likely yes | no for six. `two_phase` needs a companion test at the default |
| `replicate_weights` T11b, `support_rows` clustered class | yes: the calibrated count falls below a floor | no |
| `composite_missing_data`, `support_label` MSM twin | yes: the new label hides the status under test | no; each gains a test of the shipped label |
| `longitudinal_msm` floor set to 0 | yes | no; the label is tested in `arm_leverage_compositions` |
| `rule_and_intervention_declarations` | yes: divides out the factor | no; adds a check on the shipped SE |
| Four `learned_rule_*` modules | yes: the regime side takes a factor, the learned rule does not | slightly, in one: `test_learned_rule_arms` accepts a regime with no correction (multiplier 1) |
| `learned_rule` label tests at 1,200 rows | yes: they must clear the floor of 160 | no |
| `drtmle_fit` | yes | no; adds a count check |
| `arm_leverage` constants and derived factor | yes | slightly: the emulation test's derived branch reads the record's own multiplier. `arm_leverage_derived` checks it independently |
| `arm_leverage`, cluster-label test deleted | yes: its constant is gone | no |
| `drtmle_crossfit` floor | a relative form is needed | **yes** (m-4) |
| Two few-cluster xfails | yes | **yes** (m-6) |
| `sparse_arm_support` forecasts | yes, reviewed in step 6 | the per-reading target is 0.95, was 0.98 (0.97 for four). This is declared and reviewed |
| `sparse_arm_support` total draws (172,400) no longer pinned | acceptable: each cell's R is still pinned | no |
| `documentation_settings`, `dose_response_study`, `docs_map`, `conftest` | yes | no |

## Tests run

- Calibration, three leverage modules, `drtmle_crossfit` and four learned-rule modules: 425 passed.
- `test_sparse_arm_support.py`: only the record test fails (m-5).
- The other edited modules, `test_case_control.py` and
  `test_stratified_alternating_bit_identity.py`: 2,586 passed. Three failures and two collection
  errors came from my checkout, which left out `tests/canonical`. With its Python files restored,
  the registry failure passes and both few-cluster xfails still fail as declared. I did not run the
  rest of the two few-cluster modules, or the two C-TMLE label cases that need a committed CSV.

**Mutations**, each made in a scratch copy and reverted, against the calibration and leverage
modules unless stated:

| mutation | result |
| --- | --- |
| stratum key ignored in `arm_counts` | caught (2) |
| `aligned` does nothing | caught (2) |
| alignment ignores strata | survives those modules; caught by `stratified_drtmle_exact` (5) |
| calibration ignores strata | caught (1) |
| level-set value in place of the rescaled shape | caught (1) |
| k counts rows, not clusters | caught (1) |
| arm counts read the raw propensity | caught (1) |
| ATT and ATC residuals swapped | caught (1) |
| the weighted df cap off | caught (1) |
| `"auto"` clips the calibrated values | **survives** (m-3) |

## Not covered

- The full suite, `nox -s docs`, `tests.docs_impact`, ruff and mypy.
- The other committed study records and which of them the default change moves.
- The sensitivity code beyond the missingness tilt, the truncation curve and a reading of the
  bounds.
- Longitudinal labels were read, not probed. `RieszTMLE` was read, not run.
- The values in `sparse_arm_support_inputs.json` were not traced to their sources.
- The registered draws and any gate. I did not open the study's output or results branches.
