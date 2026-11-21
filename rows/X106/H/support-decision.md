# X106 part H support decision (M12): what a sampled refutation estimates

Rev 2, 2026-11-21 (cloud thread "Add sampled refutation"). Rev 2 adopts the
[design review](design-review.md) findings H1, H2, H5, H11 and H12 (H1 and H2 major). Plan: `rows/X106/plan.md` rev 3,
section 3.8, which asks for this decision before H's design review. Code is cited at
cleverly-tmle main `cb17f08f`. The [comparison plan](comparison-plan.md) carries out what this
page decides.

## The question

`refute(result, sample_limit=m)` is meant for a fit on `n` independent units where the default
battery (60 full refits, assessment "Refuter" table) is too slow. Two things need a definition
before any code (assessment, "Sample limits should say what they limit"; review procedure, "Does
a sample cap describe the right reference?"):

1. the estimand of a sampled verdict: what a pass or a fail says, and about which fit;
2. the outer-sample reference of the resampling refuters (`subset`, `bootstrap_stability`,
   `bootstrap_measurement_error`): what each draw is resampled from and compared with.

## Decision

**D1. A sampled refutation is the refutation procedure run on `m` units drawn from the `n`.**
The call draws a simple random sample `S` of `m` independent units without replacement (whole
clusters on a clustered fit, each unit with its whole trajectory on a panel), refits the stored
estimator on `S` (the *sampled baseline*), and runs the requested tests on the sampled baseline
exactly as `refute()` runs them on any fit of `m` units. Every reference a test reads (the
original estimate, its standard error, the no-effect value, the outcome law of a generated test,
the plasmode law, the residual check of a control) comes from the sampled baseline and the
sampled rows. Nothing from the full-data fit enters a test, so the full fit, its influence curve
and its resampling reference never meet a sampled perturbation (assessment: "must not be
implemented merely by slicing retained results").

**D2. The estimand of a sampled verdict is the verdict of the `m`-unit procedure, not a check of
the `n`-unit fit.** A pass says the analysis, refitted on these `m` units, passed the test; a fail
says it failed there. It says nothing directly about the `n`-unit fit beyond what the same
analysis on fewer units says. The report says this in words and prints the full-data estimate
beside the sampled baseline as information, never as a reference.

**D3. Calibration: a sampled verdict carries exactly the evidence of the full-data rule at `m`
units, and no other.** Why this holds exactly, not approximately:

- the `n` units are i.i.d. from `P0` (the assumption every registered calibration of these rules
  rests on, and the one the fit's own inference uses);
- `S` is drawn by a generator independent of the data, uniformly over the `m`-subsets of unit
  labels;
- so the units in `S`, in sorted label order, are i.i.d. `P0` draws of size `m` (any fixed
  `m`-subset of an i.i.d. sample is i.i.d., and a data-independent choice of subset keeps that);
- the sampled procedure applied to them is, by D1, the same deterministic-given-seeds function
  `refute()` applies to an `m`-unit data set.

One condition (review H1). The sampled data is the full data's prepared container restricted
to `S` (`CausalData.subset`, `LongitudinalData.subset`), so it keeps the column set, encodings,
treatment and strata levels and family resolved on all `n` rows. That equals a fresh preparation
of the `S` rows whenever `S` shows every treatment level and stratum and no kept column is
constant or a copy of another on `S`. The call checks this on the drawn rows before the baseline
refit: a sample that loses a treatment level (at any node) or a stratum is refused with a
`DataError`, since the fit's estimand is not defined on it; a covariate that becomes constant or
a duplicate only in the sample is recorded in `RefutationSample.departures` and every verdict is
withheld with that reason (the statistics still print). The "twin" is the estimator fitted at
seed `s` and refuted at `s` (the default `random_state=None` call on an `m`-unit fit, review H5).

Hence, under that condition and unconditionally on the full data, the sampled verdict at
`(m, n)` has the same distribution as the full-data verdict at `n = m`, for every `n >= m`; size and power do not
depend on `m/n`. The same argument holds for whole clusters when clusters are the i.i.d. unit
(the fit's cluster-robust inference assumes it). The verdict registry therefore reads the sampled
baseline's own configuration (`n = m`, its clusters, event counts and covariates per row), and a
verdict prints only where a registered rule covers a fit of that configuration. No new registry
row is needed or added: the existing rows' `n_min`, `covariates_per_row_max` and event floors
decide, so a sample below a rule's `n_min` (2,000 for the point rules) prints the statistic with
no verdict. This is what plan 3.8 calls "carries no full-data calibrated verdict": the verdict
of the full `n`-unit rule is never inherited.

Two limits the report states with D3:

- *conditional on the data the verdict is random*: another seed draws another `S` and can give
  another verdict. The seed is recorded and repeats the report;
- *power is the power at `m`*: a defect whose signal grows with `n` (a slowly vanishing bias, a
  rare-stratum positivity problem) can pass at `m` and fail at `n`. A sampled pass is weaker
  evidence than a full pass; a sampled fail is a fail of the analysis at `m`.

**D4. Outer-sample reference of the resampling refuters: the sampled data set `S` and its
sampled baseline.**

- `subset` draws `min(m, max(20, floor(f m)))` of the `m` sampled units (whole sampled
  clusters), keeps the sampled baseline's fold labels of the drawn units, and reads `rho`
  against the sampled baseline's standard error with `n = m` in the subset reference SD
  (`_readings.subset_reference_sd`).
- `bootstrap_stability` and `bootstrap_measurement_error` resample `m` units (or the sampled
  clusters) with replacement from `S`, and the inclusion rule compares the refits with the
  sampled baseline's estimate.
- the 20-draw `placebo` and `random_common_cause`, the negative control, the future-treatment
  test and the generated-outcome tests perturb `S` and compare with the sampled baseline; the
  plasmode law is fitted on `S`.

Each resampling distribution is the one the test has on any `m`-unit fit, which D3 requires.

**D5. Inclusion rule, weights and counts.** The inclusion rule is a simple random sample without
replacement of the fit's independent unit: subjects on an unclustered fit, clusters on a
clustered fit. Every unit has inclusion probability `m / N` (`N` the unit count), so no design
weight is added; supplied observation weights travel with their units and are renormalised to
mean one on `S` as `CausalData.subset` and `LongitudinalData.subset` already do
(`causal_data.py:1563-1600`). The report records the original and sampled unit and row counts,
the rule, the inclusion probability, the sample seed, the sampled baseline estimate and standard
error, and the full-data estimate. When `m >= N` nothing is sampled: the call is the full-data
analysis, bitwise equal to `sample_limit=None`, and the report says the limit did not bind.

## Alternatives rejected

| alternative | why not |
| --- | --- |
| No verdict on any sampled analysis | D3 is exact, so withholding a verdict the registry would print for an `m`-unit fit discards calibrated information for no gain. The verdict still needs a registered rule at `m`. |
| Compare sampled perturbations with the full-data estimate and SE | Mixes two analyses: the sampling noise of `S` around the `n`-fit adds to every perturbation spread, so placebo and subset over-reject as `m/n` falls (the study's mutation control measures this). Comparing a refit on `m` of `n` units with the `n`-fit is already the shipped `subset` test at fraction `m/n`. |
| `m`-out-of-`n` bootstrap from the full data with a rescaled reference | Needs a rate assumption for every estimator and rule; the shipped rules have no such derivation (CLAUDE.md, theory before claims). |
| Stratified sampling (fixed arm or stratum counts) | Fixed counts make `S` depend on the treatment, so `S` is no longer an i.i.d. sample and D3 fails; the fit's i.i.d. variance would no longer describe it. Not offered. |
| Sampling subjects inside clusters, or clusters on an unclustered fit | Breaks the independence unit the fit's inference uses, so D3 fails. Refused. |
| Slicing the retained full-data refits or influence curve | Assessment: the original fit and its reference then describe different analyses. |

## Scope consequences

- **Adapters.** D1 to D5 do not depend on the engine: point (`CausalData`), longitudinal and
  structural (`LongitudinalData`, units with whole trajectories) and continuous-time survival
  (units) all apply it through one wrapper, which refits the stored estimator on `S` and calls the
  existing per-family refutation on the sampled baseline. No adapter needs code of its own, so the
  structural and non-TMLE longitudinal fits get it as a side effect of the shared layer
  (plan 1.2: shared code improves for them; guide/decisions.md 2026-11-14 bars new work that
  extends those estimators, which this is not).
- **Split plans (review H2).** Every plan a fit accepts records how `random_partition` drew
  each repeat (scheme, requested folds, seed; `crossfit.py:366-392`), and that draw reads no
  data. The sampled baseline runs under the plan those records draw on the sampled units, bound
  to the sampled data, which is the plan a caller would build for an `m`-unit fit; the inner tests
  then treat it as any plan fit (bootstrap tests refuse a plan as they do today). No refusal.
- **Refusals.** `sampling="units"` on a clustered fit and `sampling="clusters"` on an
  unclustered fit refuse for D5's reason; an unclustered `sample_limit` below the 10 rows a fit
  needs refuses (review H14). All are `INVALID_DECLARATION` before any refit and name no roadmap
  id, since none is a missing capability.
- **Several fits on one call (review H12).** The variable-importance fan-out passes the same
  keywords to each candidate; candidates read the same sample only when they share a root seed
  (an explicit `random_state=` or seeded fits). The docstring says so.
- **Plan 3.8's wording (review H11).** "Carries no full-data calibrated verdict" is read as: no
  verdict of the `n`-unit rule is inherited; a verdict of the `m`-unit rule prints where the
  registry covers `m`. Plan 3.8 gains this line in the same plans PR.
- **Order of refusals.** Every refusal the full-data request meets, and every sampling refusal,
  comes before any refit. A refusal that depends on the sampled rows themselves (a sample with an
  arm and no event, a band-rank placebo draw outside the sampled support) is decided by the inner
  preflight on the sampled baseline, so it comes after the one baseline refit; the docstring and
  `planned_refits` say so.
- **Evidence.** D3 is a theorem about the procedure, so the evidence plan 3.8 asks for is (a)
  witnesses that the implementation is D1 (a sampled call equals `refute()` on the refitted
  sample, bitwise), and (b) a registered study that reads size under each null and power against a
  declared alternative by `m` and `m/n`, i.i.d. and clustered, beside the full-data rule at `n = m`
  and at moderate `n`, with a mutation control that shows the study detects the rejected
  full-data reference. The [comparison plan](comparison-plan.md) declares both.
