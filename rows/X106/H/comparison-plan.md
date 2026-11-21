# X106 part H comparison plan: sampled refutation

Rev 2, 2026-11-21 (cloud thread "Add sampled refutation"). Rev 2 adopts every finding of the
[design review](design-review.md) (READY AFTER FIXES: H1 to H3 major, H4 to H12 minor, H13 and
H14 nits); each change names its finding. Plan: `rows/X106/plan.md` rev 3,
section 3.8. Procedure: `external-review/scaling-assessment-2026-11-14/review-procedure.md`.
Support decision: [support-decision.md](support-decision.md) (M12), whose D1 to D5 this plan
implements. Mode: **A, changed analysis**, opt-in; the default `sample_limit=None` is bitwise the
current analysis.

Owner: this thread. Design review, implementation review and the study's pre-queue review:
independent Opus medium subagents. cleverly-tmle branch `claude/project-thread-swo2lb`, cut from
main `cb17f08f` (G5 merged, so G1 to G5 are all on main). Code is cited at that commit.

## 1. Public entry points and diagnosed bottleneck

- `cleverly.validation.refute` (`validation/refute.py:5548`), the `refute` operation of every
  diagnostics facade (`assessment.py:3908`, which binds `refute`'s signature), the
  variable-importance candidate fan-out (`_importance_assessment.py:423`, which forwards keywords
  to each candidate) and `planned_refits` (`validation/_planned_refits.py:329`, which binds the
  same signature and runs the shared `_refute_preflight`).
- Bottleneck (assessment, refutation table): every default test refits the full data. The
  default battery is 60 full refits (28.1 s at 100k with configured logistic learners; at 1m the
  2-refit probes alone take 9.1 s, 10.8 s and 13.8 s, so 60 refits are about 5 minutes with GLMs
  and far longer with the default library). The opt-in tests are 100 to 400 refits each. Cost is
  linear in refits times rows; the only way to cut it without fewer draws (out of scope, plan 1.2)
  is fewer rows, which changes the analysis and needs M12.

## 2. API

Three keywords on `refute()`, so on every binding of its signature:

| keyword | values | meaning |
| --- | --- | --- |
| `sample_limit` | `None` (default) or an `int >= 2` | the most independent units the refutation reads. `None` refutes the full data as today. With `m < N` units the call runs D1 on a simple random sample of `m` units; with `m >= N` nothing is sampled and the call is bitwise `sample_limit=None` |
| `sampling` | `None` (default), `"units"`, `"clusters"` | the inclusion rule. `None` resolves to the fit's independent unit (`"clusters"` when `data.cluster` is set, else `"units"`). An explicit value that disagrees with the fit refuses (D5). Given without `sample_limit` it is a `ValueError` |
| `random_state` | existing | the root seed. The sample is drawn from its own named child stream `_generated_child_seeds(seed, "sample", 1)[0]`, so the draws inside the sampled analysis are the draws `refute()` makes on the sampled baseline at the same root seed, and the sample consumes nothing of the shared test generator |

Malformed values (`sample_limit` not an integer, below 2, a bool; `sampling` outside the set or
without `sample_limit`) raise `ValueError` in `_validated_tests`'s position, before every
refusal, as the other malformed arguments do.

**Result.** `RefutationResult` gains `sample: RefutationSample | None` (`None` for
`sample_limit=None`). `RefutationSample` is a new frozen dataclass exported from
`cleverly.validation`: `limit`, `rule` (`"units"` or `"clusters"`), `applied` (False when
`limit >= units`), `units` and `sampled_units`, `rows` and `sampled_rows`, `inclusion_probability`
(`sampled_units / units`), `seed`, `full_estimate`, `baseline_estimate`,
`baseline_std_error`. Each test's `original` is the sampled baseline's estimate (D1). The summary
and `repr` lead with one plain line ("Refuted on a simple random sample of 2,000 of 300,000 units
(seed 17). Each test compares with the fit refitted on that sample; the full-data estimate 0.412
is shown for information only.") and the full summary adds D2's two limits. `to_frame` gains no
column; `RefutationResult.sample` holds the record. The `refute` item of a `run_all` report says
"on a sample of m of N units" when sampled.

## 3. Algorithm

`refute()` keeps its body as an internal `_refute_fit(result, request, *, seed, session, ...)`
and becomes:

1. `_validated_checkpoint`; then the shared `_refute_preflight`, which now also validates the
   sampling keywords and runs one new rule, `("sampling", _refuse_sampling)`, at the end of
   `_REQUEST_RULES` (and after `continuous_survival_rules`): the `sampling` mismatch refusals and
   the unclustered floor of 10 units (H14). `planned_refits`, `refute_refusal` and the capability row read
   the same preflight, so they refuse identically (G2's contract).
2. Resolve the root seed as today (`resolve_assessment_seed`).
3. If `sample_limit is None` or `sample_limit >= N`: run `_refute_fit` on `result` exactly as
   today (bitwise); attach `RefutationSample(applied=False, ...)` only in the second case.
4. Else draw `S`: `rng_s = default_rng(child)`; units `rng_s.choice(N, size=m, replace=False)`,
   sorted; on a clustered fit draw `m` cluster labels and take their rows (the rule of
   `_subset_draw`, `refute.py:5231-5250`, with a count in place of a fraction). Build the sampled
   data with the family's own subset (`CausalData.subset`, `LongitudinalData.subset`, the
   continuous-survival `_rows`), and subset the row-aligned user arrays
   (`negative_control_outcome`, `(n,)` or `(n, T)`; `future_treatment_control`). Before any refit,
   `check_sample` (H1) refuses with `DataError` a sample that holds no unit of a treatment level
   (at any node) or stratum the fit holds, and returns the covariates that are constant or a
   copy of another only on the sample; those withhold every verdict (`withheld` names them) and
   are recorded in `RefutationSample.departures`.
5. Refit the sampled baseline: `_bandless(result).refit(sampled, random_state=seed,
   **_intermediate_option(result))` on point, longitudinal and structural fits (G5's band-free
   estimator, as plan section 3.7 G5 hands over; a fit given `split_plan=` refits under the plan
   its generator records draw on the sampled units, bound to the sampled data, H2), and the continuous-survival estimator's own
   `refit(sampled, random_state=seed)` through its band-free `_for_estimate_refits()` copy. A
   `CleverlyError` from it is re-raised with the label "on the sampled baseline refit".
6. Run `_refute_fit` on the sampled baseline with the same request (row-aligned arrays replaced by
   their sampled rows) and root seed. Its own preflight runs first (a sampled-row refusal stops
   here, after one refit; documented). The checkpoint session is the full call's (step 7).
7. Return the inner `RefutationResult` with `sample=RefutationSample(applied=True, ...)`.

What stays expensive: the `R` refits at `m` units and one baseline refit; building the sampled
data is `O(n)` once. The full result is not copied. Memory: the sampled data (`m` rows) beside the
full result, plus what the inner tests hold at `m` (G1's one-draw-at-a-time bound applies inside).

**Replayable draws (G1).** The sample is one draw from its own child seed, so it is regenerated
from the seed wherever it is needed again (`planned_refits`, a checkpoint resume) rather than from
a generator snapshot. Inside the sampled analysis the subset, structural-subset and band-rank
draws keep G1's `generator_state`/`replay` paths unchanged, on the sampled baseline.

**Checkpoints (G3).** `checkpoint_session` builds `request_parts` from the **full** result (its
estimator, data, seeds and estimates) and, when sampled, adds a part `"sampling": {"limit": m,
"rule": ..., "seed": child, "units": N}`; `_PART_NAMES` gains it so a mismatch names "sampling".
An unsampled call writes `"sampling": null`, which matches a directory written before this
change (absent key reads as null), and a sampled directory refuses an unsampled call and the
reverse. After the baseline refit, `CheckpointSession.bind_reference` adds the baseline's
estimate and SE to every stored test's parts, so a resume whose baseline moved refuses (H10). The
sampling keywords stay out of the facade's `_UNKEYED_ARGUMENTS` (`assessment.py:3136`), so the
facade cache keys on them. `stored_draws` and `planned_refits` open the same session.

**Preview (G2).** A sampled `planned_refits` runs the preflight (step 1), draws `S` when the seed
is known (it is cheap and fits nothing), and returns one extra record, `sampled_baseline`
(1 refit, priced with `_preview` on the sampled data at the root seed; exact when the seed is
known), followed by every test priced on the sampled data. The tests' folds and repeat seeds come
from a baseline that is not fitted yet, so each test is priced at nominal counts and reads
`bound="upper"`; a note says so and repeats step 6's sampled-row refusal clause. When the seed is
drawn at the call the preview prices the sampled data of the right shape from a stand-in sample
and says so.

## 4. Option table (plan M11)

| family | `sample_limit=` | pinned by |
| --- | --- | --- |
| point (`CausalData`, every point engine that `refute` admits) | applies | witnesses W1 to W10 below; sweep row |
| longitudinal (`LongitudinalData`: LTMLE family, SDR, IPSI, the sequential and IPW estimators that `refute` admits) | applies; units with whole trajectories | W1, W4 |
| structural (`StructuralNestedMean`) | applies through the shared layer, no structural code (support decision, "Adapters") | W1 |
| continuous-time survival | applies; units | W1, W4 |
| any fit given `split_plan=` | applies: the baseline refits under the plan its generator records draw on the sampled units (H2) | W1 |
| `sampling` that disagrees with the fit's unit | refuses before any refit, `INVALID_DECLARATION` | W5 |
| augmented-trial and projection results | refused as today, before the sampling rule | existing tests |
| variable-importance candidates | each candidate runs its own sampled analysis; they share `S` when they share a root seed (explicit `random_state=` or seeded fits, H12) | W8 |

`tests/unit/test_sweep_coverage.py` gains a sampled refutation sweep over every `KINDS` fit that
`refute` admits (each either runs a two-test sampled call or meets its pinned refusal), and the
`refute` capability rows of `ASSESSMENT_CAPABILITIES` are unchanged (the keywords ride on the
existing row). Docs: the refutation page of the user guide ("Refute a sample of a large data
set"), the refutation evidence page of the technical reference (D3's claim and its evidence),
the `refute()` docstring, and the X106 roadmap contract row (h).

## 5. Witnesses (fast suite)

`tests/unit/test_refute_sampled.py`, small fits with GLM learners, each under a few seconds.

- **W1 identity (D1), reference built independently (H6).** The rows come from
  `default_rng(SeedSequence([s, 5]).spawn(1)[0] state).choice(N, m, replace=False)` written out
  in the test, and the reference is the user-level fit of the frame rows `frame.iloc[S]` with the
  same estimator settings and `random_state=s` (H1), then `refute(reference, random_state=s)`;
  every test's values, reading, verdict and detail equal the sampled call's, bitwise. Fixtures:
  point, clustered point, weighted, known treatment mechanism, strata, a band-rank placebo (pins
  a fresh request: `placebo_bands` caches the full data's bands), `split_plan=`, longitudinal,
  structural, continuous survival, and a `simultaneous=True` fit. After a sampled call an
  unsampled `refute` of the same fit is bitwise what it was before. Mutation control: a wrapper
  that passes the full result to the inner call, or draws `S` from the shared generator, fails.
- **W2 non-binding.** `sample_limit >= N` equals `sample_limit=None` bitwise and records
  `applied=False`; `sample_limit=None` equals main (the existing refute tests stay green
  unchanged).
- **W3 no full-data reference (nonzero witness).** On a fit whose full estimate and SE differ
  from the sampled baseline's: every `original` is the baseline estimate, and the subset `rho`
  recomputed with the full SE and unit count differs from the reported one (H4: the control `z`
  reads the control refit's own SE, so it has no clause here; W4's misaligned-control witness
  covers the control). A mutation that reads `result[estimand]` for the reference fails it.
- **W3b sample departures (H1).** A sample that loses an arm, a node's treatment level or a
  stratum raises `DataError` before any refit; a sample on which a binary covariate is constant
  withholds every verdict, names the column, and records it in `departures`.
- **W4 sample law.** Exactly `m` units; on a clustered fit every row of every drawn cluster and
  no row of another (no partial cluster); panel units keep every node and their `nan` pattern;
  weights renormalised to mean one on `S`; `negative_control_outcome` (both shapes) and
  `future_treatment_control` subset with the same rows (nonzero witness: a misaligned control
  changes `z`). Over 2,000 seeds on a 50-unit fit, one chi-squared test of uniform inclusion
  counts at 0.001 (H9), and the same seed on permuted outcome and treatment draws the same `S`.
- **W5 refusals.** Malformed keywords raise `ValueError` before any refusal; the split-plan and
  mismatch refusals raise `CapabilityError` with zero refits (an instrumented estimator counts
  refits); `refute_refusal`, the capability row, `planned_refits` and `refute` give the same
  record; a full-data refusal (for example a structural test a structural fit refuses) comes
  before the sampling rule.
- **W6 preview.** `planned_refits(fit, sample_limit=m, ...)` lists `sampled_baseline` with one
  refit and every test with the counts `refute` makes on the sampled rows (an instrumented run's
  refit count equals `total_refits`; learner fits within the upper bound).
- **W7 checkpoint.** A sampled call's directory refuses an unsampled call, a different limit and
  a different seed, naming "sampling" (or "seeds"), and a resume whose baseline moved (patched
  refit) refuses naming the sampled baseline (H10); an interrupted sampled call resumed equals an
  uninterrupted one bitwise; an unsampled directory's request digest is unchanged by this PR.
- **W8 facade.** `CausalStudy` diagnostics `refute(sample_limit=...)` caches under a key that
  differs from the unsampled call; `planned_refits` through the facade matches the function;
  variable-importance candidates read the same `S`.
- **W9 verdict scope (D3).** On the registered point configuration (X82 T1 law, GLM, 20
  covariates): a sample of 2,000 units prints the registry's verdict; a sample of 1,000 prints
  `passed=None` with the reason "1,000 rows (fewer than 2,000)". A clustered sample prints no
  verdict (no registered row has `clusters_min`).
- **W10 seeds.** The same `random_state` repeats the report; an unseeded fit draws and records a
  seed, and passing it back repeats the report; the recorded sample seed regenerates `S`.

## 6. Registered study `refuter-sampled` (size and power by `m` and `m/n`)

D3 makes size and power functions of `m` alone. The study is the registered evidence plan 3.8
asks for: it reads both by `m` and `m/n`, i.i.d. and clustered, beside the full-data rule at
`n = m` and at moderate `n`, and its mutation control shows that it would detect the rejected
full-data reference. It reuses the X82 point law and rules
(`tests/studies/refuter_calibration_point.py`: Gaussian outcome, 20 normal covariates, unmeasured
`U` in the treatment and the confounded control; TMLE ATE, GLM nuisances, five folds, `R = 20`
refits), so its full-data cells at `n = 2,000` sit on a registered configuration.

**Cells.** Each trial draws `n` rows from the law, fits once at `n`, and calls
`refute(fit, tests=("placebo", "subset", "negative_control_outcome"), sample_limit=m,
random_state=seed)` (the full cells call it with `sample_limit=None`).

| cell | units | `m` | `n` | `m/n` | trials | role |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| I2-F | subjects | 2,000 | 2,000 | 1 | 1,000 | full rule at `n = m` (registered configuration) |
| I2-H | subjects | 2,000 | 4,000 | 0.5 | 1,000 | sampled |
| I2-T | subjects | 2,000 | 20,000 | 0.1 | 1,000 | sampled |
| I1-F | subjects | 1,000 | 1,000 | 1 | 1,000 | full rule at a smaller `n` (below the registered `n_min`; statistics only) |
| I1-T | subjects | 1,000 | 10,000 | 0.1 | 1,000 | sampled |
| C-F | clusters of 5 | 400 clusters | 400 | 1 | 1,000 | full rule, clustered |
| C-H | clusters of 5 | 400 | 800 | 0.5 | 1,000 | sampled |
| C-T | clusters of 5 | 400 | 4,000 | 0.1 | 1,000 | sampled |
| P-4k | subjects | full | 4,000 | 1 | 50 | full rule at moderate `n` (power comparison) |
| P-20k | subjects | full | 20,000 | 1 | 50 | full rule at moderate `n` (power comparison) |

The clustered law adds a cluster effect `b ~ N(0, 0.5^2)` to the outcome and to the treatment
logit, shared by the five members, and fits with `cluster=`; its exact form, and the clustered
power sizing, are settled in the study declaration and its pre-queue review.

**Readings per trial**, read by code from the `RefutationResult` and recorded per trial: the
placebo `t` p-value, the subset `rho` p-value and the negative-control `z` p-value (two-sided at
0.05), the printed verdicts, and the sampled baseline's estimate and SE beside the full fit's.

Every `-F` cell fits at seed `s` and refutes at `s` (`random_state=None` on a fit seeded `s`),
the sampled path's seed structure (H5).

**Gates** (declared before the run; counts from the binomial, computed in the design test
`tests/unit/test_refuter_sampled_design.py`, never copied). One family-wise target (H3): the
probability of at least one false red across every gated reading, when the sampled path is D1
and the X82 rules have size 0.05 and the declared power, is at most 0.05. At 1,000 trials:

- *Size, absolute* (I2-F, I2-H, I2-T; 9 readings): at most `K = 73` rejections of 1,000 (a rule
  of size 0.05 passes with probability 0.99935, one of size 0.10 fails with 0.998). I1 and the
  clustered cells' absolute sizes are reported, not gated (H7, H8): I1 sits below the registry's
  `n_min` and covariates-per-row bound, and no clustered rule is registered.
- *Size, relative to the full rule at `n = m`* (I2-H, I2-T, I1-T, C-H, C-T; 15 readings): a two
  one-sided test of the difference of rejection rates against the matching `-F` cell, margin
  ±0.05 at 0.05 each side; equal rates of 0.05 pass with probability 0.99932 per reading (0.9976
  at 0.06), the family 0.990.
- *Power*: trials 0 to 49 of each I2 cell also run the X82 defects (stale rows for the placebo,
  half and double SE for the subset, the confounded control for the negative control), sized in
  the design test for per-trial power at least 0.95 at `m = 2,000`; pass at no fewer than 38
  detections of 50 (0.9990 per reading at power 0.90; 12 readings, 0.988). A weaker level of each
  defect, sized for per-trial power about 0.5 at `m = 2,000`, is read in the I2, I1, clustered and
  P cells and reported, not gated (H8): it shows what sampling costs in power against the full
  rule at moderate `n`, where the strong level reads near 1 everywhere.
- Family: 0.99935^9 x 0.990 x 0.988 = 0.972, a false-red probability of 0.028.
- *Mutation control (the rejected reference)*: in I2-T, I1-T and C-T, the subset `rho`
  recomputed from each trial's recorded refits with the full fit's SE and unit count (what a
  sliced implementation would read; costs no fit) is passed through the same absolute and
  relative gate functions, which must return red (H4). At `m/n = 0.1` that reading multiplies
  `rho` by about 0.57 and rejects about 0.9 of null trials, so red is certain at 1,000 trials. The
  control `z` is not mutated: it reads the control refit's own SE (H4).
- *Verdict scope*: every I2 trial prints a verdict for each rule and every I1 and clustered trial
  prints `passed=None`; checked by code.

**Red reading** (declared): a red absolute size or power cell in a full cell is a finding on the
X82 rule, routed to the refutation owner, not to H; a red relative or absolute cell in a sampled
cell whose full partner is green is a defect suspect in the sampled path and is diagnosed first
(W1's identity on the failing trials' seeds), never re-run to change the count.

**Cost** (H3; measured by the reviewer's probe, to be confirmed by a 20-trial pilot per cell):
fit 0.07 s at 2,000 rows and 0.13 s at 20,000, the three-test refute 1.13 s, so a size trial is
about 1.3 s. 8,000 size trials, the power refits and P-4k/P-20k (about 11 s a trial) come to about
4 CPU-hours, about an hour on a 4-core cloud runner, run from a mechanical brief.

**Registration.** A `StudyRecord` with its properties (`refuter_size/<cell>__<rule>`,
`refuter_size_relative/...`, `refuter_power/...`, `refuter_mutation/...`), committed artifacts,
and an implementation-validation-grid row for "sampled refutation" whose verdict the fast suite
recomputes from the artifacts. No `VerdictEvidence` row changes (D3).

## 7. Performance comparison (benefit, not support)

A performance comparison grants no support (plan 2.1); it shows the option does what it is for.
Fixture: the assessment's refutation family (configured logistic learners, five folds, two
covariates). Default battery (`placebo`, `random_common_cause`, `subset`).

- **P1 (primary)**: 300k rows, `sample_limit=20_000` against `None`; acceptance: the lower 95%
  bound of the mean paired log ratio (unsampled over sampled wall time) at least `log(5)`, pairs
  sized by plan 2.2's formula from a 5-pair pilot, measured as G1's blocked pairs (three
  alternating processes per arm, median; harness `rows/X106/G1/evidence/2026-11-20/harness/drive_block.py`)
  because single-process times on 4-core containers jump about 25% between modes.
- **P2 (overhead)**: 300k, `sample_limit=20_000` against `refute()` on the sampled baseline
  fitted beforehand (the identical inner work); pairs sized by plan 2.2's formula on its own
  pilot, at least 7, REVISE above 30 (H13); upper 95% bound of the ratio at most 1.10, with
  the sampled call's extra time attributed to the baseline refit and the subset build in stage
  markers.
- **M1 (memory, reported)**: 1m rows, `sample_limit=20_000`: incremental stage RSS of the sampled
  call against the unsampled 2-refit probe, labelled as the procedure requires.
- **N1**: `sample_limit=None` is bitwise main (W2), so no small-data timing cell is needed.

Evidence: `rows/X106/H/evidence/<date>/`; packet `rows/X106/H/acceptance.md`.

## 8. Order and merge

1. This plan and the support decision: design review (Opus medium), remediation.
2. Implementation on `claude/project-thread-swo2lb` with W1 to W10, docs and the prose ledger;
   implementation review; remediation.
3. Study declaration and design test; pre-queue study design review; pilot; mechanical runner
   brief to the coordinator; run; read and register.
4. P1, P2, M1 in this thread (short).
5. Acceptance packet, cleverly-tmle PR once the study's results are committed, admin-merge on
   green CI, plans close-out lines, merge line to the coordinator for the X106 lead thread.

Rollback: the option is opt-in and the default path is bitwise main, so a revert removes the
keywords and the study with no effect on any other result.
