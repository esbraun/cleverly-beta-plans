# X106 part G design review, round 2 (G1, G2, G3, G5)

Stage: **plan review** (procedure "Review the plan before implementation"), second round.
Reviewed, each rev 2 of 2026-11-20: `rows/X106/G1/comparison-plan.md`,
`rows/X106/G2/comparison-plan.md`, `rows/X106/G3/comparison-plan.md`,
`rows/X106/G5/comparison-plan.md` with its new pilot directory
`rows/X106/G5/evidence/2026-11-20-pilot/rev2/`. Round 1 is
[design-review.md](design-review.md) (findings 1 to 37); this file checks each of them and
continues the numbering from 38. Binding context, not reopened: `rows/X106/plan.md` rev 3
sections 2 and 3.7, `external-review/scaling-assessment-2026-11-14/review-procedure.md`. Code:
cleverly-tmle main `6e54011d`, and X104's open branch `origin/claude/project-thread-738fyr` read
with `git show`. Independent design review, 2026-11-20.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| G1 replayable subset and banded-placebo draws | READY | none (56 is a nit) |
| G2 refutation fit-count preview | READY AFTER FIXES (38 and 40 before implementation) | 38, 40 |
| G3 checkpoints and progress | READY AFTER FIXES | none major (44, 45) |
| G5c `future_treatment` control fit without band | READY AFTER FIXES | none major (47) |
| G5e longitudinal plasmode target built once | REVISE | 49, 50 |
| G5g point refits skip the band | READY AFTER FIXES | none major (52) |
| G5a, G5b, G5d, G5f "assessed, below threshold" | READY AFTER FIXES (55 before the packet records them) | none major |
| G5e point "assessed, below threshold" | REVISE | 54 |

Counts of new findings: **blocker 0, major 5, minor 9, nit 5.** Round 1: 30 resolved, 7 partly
resolved, 0 not resolved.

## How the checks were made

Small read-only probes on this container, thread variables at 1, main's `src/` through the
repository venv. Scripts are in the session scratchpad (`review2/plans_probe.py`). No number
here counts toward any pilot.

- **Longitudinal plasmode target.** On the fixture of
  `tests/unit/test_longitudinal_generated_outcomes.py` at n = 400, two calls of
  `_longitudinal_plasmode_target` gave the same truth in `float.hex`, so the build is
  deterministic in one process. The law was not enumerable (Monte Carlo, 64 draws per support
  point). Each build called `resolve_plans` 8 times, each on a fresh simulated-history panel of
  25,600 rows built by `_histories`.
- **Clustered point plasmode draw.** The invariant part of `PlasmodeLaw._rows`
  (`np.unique(clusters)` and one `flatnonzero(clusters == label)` per cluster), timed alone at
  n = 100,000: 0.048 s per draw with 1,000 clusters, 0.325 s with 10,000.
- **Estimator configuration.** None of `TMLE`, `LTMLE`, `StructuralNestedMean` has `get_params`.
  Each of TMLE's 53 constructor names is an attribute; LTMLE lacks `refused`.
- **Code reads.** Every claim below cites the line it rests on. The recorded profiles were read
  in full; the figures quoted under finding 55 are computed from them.

## Round 1 findings

| # | component | status | note |
| --- | --- | --- | --- |
| 1 | G1 | resolved | M3 floor 192 MB, and a `tracemalloc` measurement of one S3 data set first |
| 2 | G1, G3 | resolved | in-process reference, committed hashes in the packet only (G1 W1, G3 W4) |
| 3 | G1 | resolved | W4 differential with a list-appending mutation control |
| 4 | G1 | resolved | one-pass S1 on point and longitudinal fits; the argument holds (`refute.py:5599-5615`, `_subset_draw` cannot raise) |
| 5 | G1 | resolved | the `survival/engine.py:1513-1514` form and a `_SAFE` entry; see nit 56 |
| 6 | G1 | resolved | support evaluated twice, stated as a requirement, counted in W1 |
| 7 | G1 | resolved | runner thread and the written formula |
| 8 | G1 | resolved | locators, panel known mechanisms, structural W3, W2's later tests |
| 9 | G2 | resolved | separate `planned_refits` with shared parsing and preflight; see 40 and 42 |
| 10 | G2 | resolved | structural subset check and survival subset guard declared not previewed, pinned in W3 |
| 11 | G2 | partly | labels corrected, but no mechanism prices a whole refit at nominal caps (38), and the noise row is not exact on learned-rule or structural fits (41) |
| 12 | G2 | resolved | |
| 13 | G2 | resolved | |
| 14 | G2 | resolved | total defined over the stacked frame; see nit 43 |
| 15 | G2 | resolved | |
| 16 | G3 | partly | key specified per family, but its estimator part names a method no estimator has (44) |
| 17 | G3 | resolved | |
| 18 | G3 | resolved | `checkpoint.child(name)`; see nit 46 |
| 19 | G3 | resolved | |
| 20 | G3 | resolved | |
| 21 | G3 | resolved | |
| 22 | G1, G3, G5 | resolved | field walk through `struct.pack` |
| 23 | G3 | resolved | |
| 24 | G3 | resolved | |
| 25 | G5c | partly | an unprofiled pilot is recorded, but 3 pairs, not 5, and the profiled 4.17 s figure still has no file (48) |
| 26 | G5c | resolved | |
| 27 | G5c | resolved | memo dropped |
| 28 | G5c | resolved | warning functions named, list deferred to the PR, acceptable |
| 29 | G5g | resolved | rule `result.simultaneous is not None`; on the point path the only reads are `tmle.py:2963` and `:3409`, and the rule covers both |
| 30 | G5g | resolved | a 20k pair (ratio 16, bitwise), threshold 5.0, acceptance pilot at 100k by plan 2.2 |
| 31 | G5g | partly | continuous survival left conditional although the code decides it (52) |
| 32 | G5g, G5c | resolved | |
| 33 | G5 | partly | full profiles recorded, but the point runs record no command or environment, and several quoted figures do not match the files (55) |
| 34 | G5d, G5e | resolved | longitudinal and survival targets profiled, verdicts scoped; see 54 for a scope still too wide |
| 35 | G5 | partly | measured for G5a and G5b at p = 6 and 200; G5e's storage item (plasmode copies) not measured |
| 36 | G5 | resolved | |
| 37 | G5b, G5c | partly | specified, but the cases and the naming function are wrong (47) |

## Findings: G1

No new finding above nit. The one-pass argument was checked against the code: in the subset
branch nothing between the draw and the refit reads `rng` (`data.subset`, `_sliced_folds`,
`frozen_rule()` and `refit` do not), `_subset_draw` cannot raise for a valid fraction, and the
draw-0 metadata the record reads after the loop (`drawn[0][1]`, `drawn[0][2]`) is a pair of
scalars to keep. `_band_extremes_check` reads the bands and the policies, never a draw, so
running it after pass 1 is unchanged. The PCG64 guard holds, since `refute()` and the
continuous-survival adapter both build their generator from a resolved integer seed
(`refute.py:5323-5324`, `_continuous_survival_refute.py:292`).

### 56. Nit (G1). Two `_SAFE` entries with specific fragments

W9 matches `_SAFE` by file and a substring of the line (`test_assessment_cache_budget.py:836`).
An entry `("validation/refute.py", "default_rng()")` would also pass any later unseeded
`default_rng()` in that file. Pass 2 lives at two sites at least (`refute.py` for structural S1
and S3, `_continuous_survival_refute.py` for S2). Remediation: one entry per file, each with a
fragment specific to the line (for example `twin = np.random.default_rng()`).

## Findings: G2

### 38. Major (G2). Nothing prices a whole refit at nominal caps

Every upper row in the pricing table rests on "nominal caps with no constant-fold skip
(`_planned_fits.count_nominal`, the form part I uses for bootstrap replicates)". But
`count_nominal` (`_planned_fits.py:726-755`) counts one learner's fits. No engine's
`_planned_refit` has a nominal mode (`tmle.py:2717-2733`, `longitudinal/estimator.py:7835-7850`,
`survival/engine.py:745`, `ep.py:1607`). Part I's bootstrap rows are built inside each engine's
`_planned_fits`, with engine-specific lower bounds (`tmle.py:2535-2568`: `min_fits` is
`fits * fewest // nominal` for continuous nuisances and 0 otherwise; `ctmle.py:3347`;
`longitudinal/estimator.py:6955`). So the plan names a helper for the leaf count but no path
that runs a whole refit preview at nominal counts. That covers placebo, subset, the generated
tests, plasmode and both bootstrap tests, which is most of what the preview reports.

Remediation: add a `nominal: bool = False` keyword to every engine's `_planned_refit` (and to
the new structural one), threading a `FitCounter(nominal=True)` through the same plan the
engine already builds for its bootstrap replicates. Extend
`test_every_engine_defines_a_preview_beside_its_fit` to require the keyword. Define `min_fits`
for each upper row by part I's rule, and say what it means when a draw fails (finding 39).

### 39. Minor (G2). `min_fits` is not a lower bound when a draw fails

The bootstrap row says "`min_fits` assumes none drops". A refit that raises inside
`_run_empirical_refits` is retained as a failure (`refute.py:3420-3434`), and a refit may fail
after some of its learners have fitted, so the realized count can fall below `min_fits` on any
upper row. W1 asserts `[min_fits, learner_fits]` and would then fail on a correct preview.
Remediation: state `min_fits` as the floor when no draw fails, write that in `notes` and the
docstring, and keep W1's fixtures free of failures (or count fits only over the successful
draws).

### 40. Major (G2, with G5e). The shared preflight builds the longitudinal plasmode target

The preview runs "one preflight function, extracted from today's `refute()` body
(`refute.py:5240-5296`)". That span includes `_first_refusal`, whose
`_refuse_generated_eligibility` calls `_validate_generated_eligibility` (`:1786-1798`), and the
body's own `_validate_generated_eligibility` call (`:5293-5296`). On a longitudinal fit with
`plasmode` these call `_longitudinal_plasmode_target` (`:2299-2358`). It fits the frozen law (a
scikit-learn `LogisticRegression` or `LinearRegression` per covariate column, treatment node
and censoring node, `_longitudinal_plasmode.py:142-205`) and computes the Monte Carlo truth:
15.5 s per build at 100k in the G5 pilot. Through a facade, `_require("refute", ...)` builds it
once more before the library call. So a preview of that request:

- is not "fits nothing" (W2 holds only because the counting learner never sees the law's
  scikit-learn models);
- costs about 31 s on the pilot fixture, while the declared cost bound covers only the default
  tests;
- after G5e as planned, files the target in the result's assessment cache, which contradicts W6
  ("the assessment cache gains no entry from the preview").

Remediation: decide before implementation, together with G5e (finding 51 proposes the shared
fix). Preferred: split `_longitudinal_plasmode_target` into a fit-free refusal part (the
structure checks, `_held_parameter`, `_validate_hazard_process`) and the build. The request
rules and the preview run only the refusal part; `refute()` builds once. Refusal parity is kept,
because every refusal the function raises today is raised before `LongitudinalPlasmodeLaw.fit`.
If the build stays in the preflight, the preview reports the law's models as a `preparation`
row (the plan's table names only the point law's treatment model), the cost bound and W2's
wording say so, and W6 admits the G5e entry.

### 41. Minor (G2). The "exact" noise row prices a different refit on two families

- **Learned-rule fits.** The noise refits run with `hold_rule=True` (`refute.py:5554-5561`), so
  `refit` uses `frozen_rule_replay(estimator, held, ...)`, a copy whose `learned_rule` is the
  frozen rule (`interventions/learned.py:853-873`). A pseudo-outcome rule fits its rule learner
  inside each fold (`learned.py:886-893`); the frozen replay fits none. `refit_plan` prices
  `result.estimator` itself (`_planned_fits.py:1234-1248`), so the "exact" label overcounts.
  Subset and the generated tests hold the rule too.
- **Structural fits.** The noise refits pass `frozen_folds=structural_frozen_folds(result)`
  (`refute.py:5551-5553`); `refit_plan` passes no folds.

Remediation: price the noise row with the estimator and options the refit receives: the replay
copy from `_frozen_rule(result)` (fit-free, `refute.py:1442-1450`), `seed=fit_seed`,
`frozen_folds` and `frozen_seeds` as at `:5545-5561`. Use the replay copy for every `hold_rule`
test. Add a W1 fixture with a pseudo-outcome learned rule, on which pricing `result.estimator`
must fail the exact equality.

### 42. Minor (G2, G3). `planned_refits` will take `checkpoint` and `progress`

The preview "takes exactly `refute`'s keywords", and G3, cut from G2's head, adds `checkpoint=`
and `progress=` to `refute`. That brings back round 1's point about keywords that mean nothing
beside a preview. Remediation: say now what they do. A useful reading: the preview opens the
checkpoint read-only, refuses a mismatched request as `refute` would, and reports stored and
remaining draws per test, so `refits` counts what a resume would run; `progress` is ignored and
the docstring says so (or refused). Pin it in G3's witnesses.

### 43. Nit (G2). Seed-spread refits can be exact by the plan's own rule

"A row is exact only where the refit's data, folds and seeds are all known before any draw."
The seed-spread baseline refits refit the original data at child seeds known in advance
(`refute.py:5569-5574`), so `R` fit-free previews price them exactly. Either price them so, or
say the cost of `R` previews at 100k is why they stay upper. Also name the column the variable
importance total sums (`learner_fits` over the per-test rows only, if `to_frame()` carries total
rows).

## Findings: G3

The fields the key names exist: `provenance.data_fingerprint` on `TMLEResult`
(`estimators/base.py:590`), `LongitudinalResult` (`longitudinal/estimator.py:1943`, built at
`:8351`), and the structural result (`structural.py:1931-1937`, inside its provenance). The
draw-file, merge, callback and cache-pinning designs resolve findings 19 to 21 as stated.

### 44. Minor (G3). The estimator part of the key needs a definition, not `get_params`

- No estimator has `get_params` (probe). Define the walk: each constructor parameter name read
  as an attribute (all 53 for TMLE; LTMLE has no `refused` attribute), through `_normalize`.
- Learners' own parameters can hold callables (a `FunctionTransformer(func=lambda ...)` in a
  pipeline). `_normalize` falls back to `repr` for them (`_assessment_cache.py:107-108`), which
  holds an address, so the resume refuses in every new process: the failure W1's subprocess case
  is meant to rule out. Normalize a callable by module and qualname, and refuse (naming it) a
  lambda or local function whose qualname is not unique.
- A learner with no `get_params` is keyed by class qualname alone. Say that the estimates part
  (psi and SE in `float.hex`) is what separates two such configurations.
- `TMLEResult.provenance` may be `None` (`base.py:590`). Give the fallback
  (`provenance.data_fingerprint(result.data)`, `provenance.py:96`). The point data fingerprint
  omits weights, cluster ids and missingness (`provenance.py:116-121`); say the estimates part
  covers them too.

### 45. Minor (G3). An interrupted unseeded call never shows its seed

On an unseeded fit `resolve_assessment_seed` draws fresh entropy (`utils/random.py:81-82`). A
call stopped by the progress callback raises before it returns the result that names the seed,
so "pass that seed as `random_state=`" cannot be followed from what the user saw. Remediation:
the seed-mismatch refusal names the seed stored in `request.json` and the argument to pass. Add
the case to W3.

### 46. Nit (G3). Names, cache hits and version granularity

Candidate names are variable names (`kept_fits` keys, X104 `_importance_assessment.py:124`) and
may hold `/` or `..`. Use a sanitized or digested directory name, record the mapping in the
parent directory, and refuse collisions. A facade cache hit returns the stored answer without
opening the checkpoint, so a mismatched directory is not reported then; say so. Development
commits can share `cleverly.__version__`; note that the version check does not separate them.

## Findings: G5c and the information items

The change itself is sound. The 100k pilot gives identical `float.hex` values and ratios of
12.7, 14.6 and 11.6. With those three pairs the plan 2.2 formula already gives n = 7: mean log
ratio 2.56, SD 0.12, `s_80` about 0.25, margin 0.47 against log 5.

### 47. Minor (G5b, G5c). The learner clause has three cases, and the naming function is wrong

- `_future_treatment_test` falls back to `getattr(template, "pseudo_learner", None)`, and with
  none "the default library stands in" (`refute.py:4712-4716`). The clause covers only the
  outcome learner and the pseudo-outcome learner. Add the default-library case.
- `_control_estimator` uses `getattr(estimator, "pseudo_learner", learner)`
  (`refute.py:4660-4664`). A point estimator has no pseudo-outcome learner, so it keeps the
  classifier and the control refit fails. G5b's swap clause can appear only on a longitudinal
  fit; the witness's swap case must be longitudinal, and the point case is a failure, not a
  clause.
- Summaries name learners through `_summary/_learners.py:learner_name`.
  `_interpretation.learner_fingerprint` is the calibration fingerprint with every resolved
  parameter (`validation/_interpretation.py:78-100`). Use `learner_name` (its `None` reading is
  the default-library phrase).

### 48. Nit (G5c). Pilot size and the unrecorded profile figure

The pilot has 3 pairs where plan 2.2's default is 5. It does not change n (above), but say so
or run two more. The table's "4.17 s of 4.54 s" is still a profiled figure with no file in the
evidence. Cite the unprofiled pilot instead.

## Findings: G5e longitudinal

### 49. Major (G5e). The per-label plan memo changes the truth for dynamic regimens

The plan says `resolve_plans` and `encode_assignment` "are called with the same regimen on the
same data for every truth call", so "the resolved plan per regimen label is computed once per
target build". The data are not the same. `_policy_density` resolves the regimen on
`_histories(law, rows, blocks, treatment)` (`_longitudinal_plasmode.py:538-595`), a panel of
simulated histories that is new at every node of every truth call. Its row count is the support
size times the draw count (`truth`, `:428-432`), which differs between the pilot truth
(`PILOT_DRAWS = 64`) and the final one whenever the sized draw count differs, and grows per node
in an enumerated truth (`_expand`). A `DynamicRegimen` rule or a `Stochastic` node reads those
histories, and the plasmode supports both (`tests/unit/test_longitudinal_plasmode.py:62-63`,
tests at `:160`, `:168`, `:209`). A memo per label would return one history's plan for another
and change the truth. The pilot fixture's regimens are static (`{"always": 1, "never": 0}`), so
it could not show this.

The profile attribution is also off. `resolve_plans` has 26 calls and `_resolve_plan` 36: 16
single-regimen calls from the truths (8 per build, as the probe found) and 10 two-regimen calls
from the 10 refits. So the target makes 16 of the 36 `encode_assignment` calls, not 36.

Remediation: restrict the change to static regimens (not `DynamicRegimen`). For them
`plan.values[:, node]` is constant across rows, so the density can be read from one resolution
on the support and broadcast, bitwise. That also skips `_histories` (7.2 s of the profile, mostly
`LongitudinalData.subset`), which exists only to feed the resolver. Keep the per-call
resolution for dynamic and stochastic regimens. Witnesses: the plasmode fixtures with `RULE` and
`COIN` equal the baseline under the field walk; mutation control: applying the static shortcut
to a dynamic regimen must fail.

### 50. Major (G5e). The projection double-counts, and the 2.0 threshold has no margin

The projection takes 37 s to about 11 s by removing one 15.5 s build and "the 10.2 s of
`encode_assignment`" down to 0.6 s. After one build is removed, at most the remaining build's
share of `encode_assignment` is left: about 5 s even if every second of it were a truth call.
So the projection is 36.7 − 15.8 − (at most about 4.5) ≈ 16.4 s, a ratio of about 2.2 against
the threshold of 2.0. Without the encode part (which finding 49 restricts to static regimens)
it is about 20.9 s, a ratio of 1.76, which is REVISE under plan 2.2.

Remediation: redo the projection from the profile. Set the threshold from a 5-pair unprofiled
pilot of the actual change, run before acceptance as plan 2.2 requires. The static-regimen
bypass of `_histories` and `resolve_plans` (finding 49) removes about 8.9 s per build
(`_policy_density`, 17.8 s over 16 calls), which projects about 12 s, roughly 3x, and leaves a
real margin over 2.0.

### 51. Minor (G5e). Filing the target in the assessment cache: persistence, budget and a simpler route

- The cache is saved with the result (`longitudinal/estimator.py:1957-1963`;
  `AssessmentCache.__reduce__`, `_assessment_cache.py:271-283`), so the target is saved too, and
  "nothing outlives the result" holds only in memory. After `cleverly.load()` on another version
  (which warns and loads as saved), the new code would combine the old code's truth with its own
  draws. That mixes two versions; it is more than returning a stored answer as saved.
- Say whether the entry is evictable. The build sets no mark (the law fits scikit-learn
  directly), so `_cached` would ask the eviction rule, which finds no row for a private operation
  and keeps it (`_assessment_cache.py:137-145`). Since the build is deterministic, evictable is
  also safe. Its byte count is small: the law's `support` is `result.data`, a data container,
  where `_payload_nbytes` stops. Cite the precedent of an internal intermediate in the cache,
  `sensitivity.derived_risk_ratio` through `_cached` (`sensitivity/_derived.py`).
- A direct `cleverly.validation.refute()` now writes the result's cache, which it never did
  before. G2's W6 conflicts with this (finding 40).

Remediation: prefer finding 40's split. If the request rules, the facade's `_require` and the
preview run only the fit-free refusal part, and the body builds once, the three builds become
one with no memo, no cache entry and no persistence question. If a memo is kept, keep it out of
persistence (or key it on `cleverly.__version__`), state its evictability, and amend G2's W6.
Either way, list the warnings the build can raise (`LogisticRegression` convergence), which now
appear once instead of two or three times.

## Findings: G5g

### 52. Minor (G5g). Settle continuous survival now: its refit band is built and ungated

`_for_estimate_refits` drops only the bootstrap (`survival/engine.py:879-894`), and `fit` builds
the band whenever `self.simultaneous` is set (`:833`), with none of the point path's
data-dependent gates. Inside `simultaneous_bands` a refit's estimates can still refuse (constant
arm cell, `refuse_inference` on a member; `inference/multiplier.py:1032-1060`) where the
original fit passed. So `result.simultaneous is not None` does not imply that the refit's band
passes. Turning it off would turn a refit that raises (an aborted call through `refit`, or a
retained failure in `_run_empirical_refits`) into a success, which is not bitwise. Remediation:
record continuous survival as "band built on refit, not changed: its band is ungated and can
refuse per draw". Otherwise declare the difference under plan 2.1 with a witness. Replace the
conditional sentence either way.

### 53. Nit (G5g). Record or drop the longitudinal pilot claim; name the warnings

"Two regimens at 20k, refute 1.08 s baseline against 1.10 s" has no output file
(`pilot_band.py g5g_long` is in the directory, its output is not), and whether that fit built a
band is unrecorded. The longitudinal exclusion stands on finding 29's reads anyway. As for G5c,
list the warnings the band code can raise on a refit and say they no longer appear.

## Findings: G5 below-threshold verdicts

### 54. Major (G5e point). Clustered plasmode draws repeat an O(n·K) invariant step

`PlasmodeLaw._rows` rebuilds `labels = np.unique(self.clusters)` and
`members = [np.flatnonzero(self.clusters == label) for label in labels]` on every draw of a
clustered fit (`_point_generated.py:906-915`). The step is invariant across draws and costs
O(n·K). At n = 100k it took 0.048 s per draw with 1,000 clusters and 0.325 s with 10,000
(probe). The pilot fixture's refit takes 0.16 to 0.21 s. So on a clustered fit the step meets
the plan's own threshold (invariant, at least 5%), and with many clusters it exceeds the refit.
The recorded point verdict measured iid draws only. Clustered plasmode is supported (the
eligibility check refuses weights, not clusters; the law keeps `clusters`, `:829`).

Remediation: scope the recorded verdict to iid fits. Change the clustered path under bitwise
mode: compute `labels` and `members` once when the law is built, as `_BootstrapDesign` already
keeps `members` (`inference/bootstrap.py:118-134`). The generator calls and the concatenation
order are unchanged, so the draws stay bitwise. Witness: a clustered plasmode fixture equals the
baseline under the field walk, and a counting hook sees one member computation per call.

### 55. Minor (G5). The evidence still does not support every quoted figure

- `point_prof.py` prints no environment and no arguments, so the six point profiles do not say
  their n or draw count (the files imply 10 plasmode draws, 2 noise draws, 40 measurement-error
  draws). `lprof.py` prints the environment but not `R`.
- Figures that differ from the files: point plasmode outside the refit is 32 ms per draw
  (`replacement`, 0.321 s over 10), not 28; the frozen `cumsum` is 1.6 ms per draw (0.016 s over
  10), not "under 1 ms"; the measurement-error resample is 7.5 ms (`sample`, 0.300 s over 40),
  not 9. The noise `hstack` figure cannot be read from the file, because `_noise_data` has no
  callee section. None of these moves a verdict across 5%.
- G5e's storage item (plasmode copies) was not measured in `mem.py`, though its docstring names
  G5e.

Remediation: print `sys.argv` and the environment in every profile, quote each verdict's numbers
from the files, and either measure the plasmode draw's allocation or scope the storage verdict to
G5a and G5b.

## Checks with no finding

- G1's two-pass sites and one-pass form keep `refute()`'s consumption order. Between the first
  draw and the last subset refit, `refute.py:5324-5615` has no generator reader beyond those round 1
  listed.
- G2's routing: `DiagnosticsFacade.refute` already binds, validates and requires before
  `_invoke` (`assessment.py:3655-3664`), so `planned_refits` can share that prefix and skip
  `_invoke` (and with it `_cached`), as the plan says. The banded replay from refute's initial
  state is exact, since the banded sets are the first consumer of `rng` (`refute.py:5340-5352`;
  `MarkovKernel.fit` takes no generator). `_placebo_preflight` fits nothing (`:4880-4892`). The
  negative-control and future-treatment rows can be exact: their data, seed and folds are fixed
  before any draw (`:5640-5655`, `:4686-4724`).
- G3: the generated and bootstrap tests remain functions of the request, the fit and the seed
  descriptor. `LongitudinalPlasmodeLaw.fit` uses `LogisticRegression(C=1e4, max_iter=5000)` with
  the deterministic lbfgs solver, and `LinearRegression`, so a resume rebuilds the same law in the
  same environment.
- G5e determinism: the law fit is deterministic in one process, and every truth call takes an
  explicit seed (`seed=index`, `seed=1000 + index`, `refute.py:2343-2350`). The probe found equal
  truths over two builds. Key parts `(estimand, _normalize(process), name)` suffice inside one
  result: the registered processes are scalar dataclasses whose `repr` is exact, and
  `dataclasses.replace` gives a new result an empty cache (`init=False`).
- G5g on the point path: the only reads of `simultaneous` in `estimators/` fit code are
  `tmle.py:2963` and `:3409`. `refuse_after_repeats` reads only the estimator's `repeats`, and
  the band-internal refusals in `simultaneous_bands` are either gated in the TMLE block or depend
  only on configuration. So under the rule a refit's estimates and refusals are unchanged. No
  refutation reads a refit's band (no `simultaneous` reference in `refute.py` or the `validation/_*.py` modules). The 20k pair
  is bitwise in every value.
- G5a, G5b, G5d, G5f: the shares rebuilt from the full profiles agree with the table within the
  differences listed in 55. `mem.txt` shows that the noise draw allocates one covariate copy (the
  refit's input) and that `with_outcome` shares the covariates, so the storage halves of G5a and
  G5b need no change.
