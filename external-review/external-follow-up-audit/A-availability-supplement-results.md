# A · Public planning supplement, worker #142

**Decision.** All 11 declarations reached their intended checks on both installations. The three new full catalogs agree with all 36 named planning decisions per build. Keep A-107 retired. The new examples support the alternatives in EFA-095 and the receiver correction in EFA-097. One part of the prior BRR error gives unusable advice, detailed below. No new independent catalog discrepancy or further run is indicated.

## Evidence and controls

The [brief](briefs/A-availability-supplement.md) and [probe](probes/A/availability_supplement.py) ran via `bash briefs/short.sh a-availability-supplement 43cafadcab43c9ce8f36f5cb39e2291454003b7e`. The coordinator verified three transfers. [Environment](runs/wave-a-availability-supplement.txt) commit `87ed3523e20` records the pins. The paired results are in two separate commits.

| Build | Deposit | Records | Exit | Seconds | Peak process RSS, KiB |
| --- | --- | ---: | ---: | ---: | ---: |
| [Editable source](runs/A-availability-supplement/source.jsonl) | `3f00233d2c0` | 13 | [0](runs/A-availability-supplement/source.status) | [6.94](runs/A-availability-supplement/source.time) | 307928 |
| [PyPI wheel](runs/A-availability-supplement/wheel.jsonl) | `783a19a307c` | 13 | [0](runs/A-availability-supplement/wheel.status) | [6.35](runs/A-availability-supplement/wheel.time) | 253124 |

Line 1 identifies checkout `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and distinct `src` and `site-packages` roots. Both report cleverly 0.2.11, Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1 and scikit-learn 1.10.0. The four guide hashes refer to the same **checkout** in both runs. Each build matched its own three A-narration module hashes. All six thread controls read one. The strict [fit guard](probes/A/availability.py#L58-L74) caught the synthetic sentinel on each build, with no preprocessing exemption.

Seed 72116243 produced 1,280 rows, digest prefix `5153b2c97af2` versus prior map `489e9c32426b`. Flipping the first treatment gave `7e5eeb2e8c66` on both. Line 13 confirms eleven labels in the declared sequence and identical input manifest `77f4468ea31dc65aa030eb4d21ad0aeca74a3854e6f54297f96c03b2a277b2b5`. All reported input checks passed. No warnings, stderr, outer errors or unexpected guard stops. The nested refusals and binding error below are visible despite exit zero.

## What the three catalogs establish

Lines 2, 6 and 7 each have twelve distinct expected names, matching frame and record fields and consistent availability flags. The [comparator](probes/A/availability.py#L273-L345) rejected a dropped row, five changed table fields and five changed refusal fields on each catalog. The 13 positive defaults returned plans. All 23 negative defaults raised typed capability errors matching the declared code, condition, alternative, roadmap and message after prefixing the method and target. Counts below are **model fits in a preview**. A ≤ sign marks `exact=False`.

| Line and target | TMLE | SDR | IPSI | G-computation | IPW | Parametric g-formula |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 · Interior dose curve | 20 | Refused | Refused | Refused | Refused | Refused |
| 6 · Risk by visit | ≤80 | ≤100 | ≤100 | ≤8 | 2 | 5 |
| 7 · Competing events by visit | ≤140 | ≤160 | ≤160 | ≤14 | 2 | 5 |

The other six names refused throughout. Both visit targets use two regimens and two horizons on the same frame (`e817893cdfcc`). Both causes occur in each risk set and are mutually exclusive. After a first event the second treatment, covariate and all second outcomes are missing. These are **regimen means**. They do not resolve the fixed continuous-treatment contrast in EFA-094 or the separable contrast in EFA-095.

Combined with the [prior 62 full catalogs](briefs/A-availability-results.md#maps-and-controls), coverage is **65 full catalogs and 780 named checks per installation**, retaining the earlier 21 default mismatches across nine declarations. Lines 10–12 below select individual rows and do not add full catalogs. Preserve the original invalid fixtures, four caught map errors per build, and interrupted source trial object. There are still only 27 paired observations from the original runtime declaration.

## Build differences and signatures

- **Dose, lines 2–5.** Doses 1.65 and 2.35, bandwidth 0.22 and support [1.25, 2.75] lie inside the observed [1.03, 2.97] grid, satisfying the [margin rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/policies.md#L352-L354). Named and object defaults both return 20 fits and 360 candidate fits. Both builds retain 1,073,741,824 bytes on the runtime object. Source returns the same counts under either budget spelling. Wheel refuses both at planning with `MethodConfigurationError`, `implementation_gap`, X95, and directs the user to omit the field. The [release settings](https://github.com/esbraun/cleverly-tmle/blob/5535a74b62a626d1de2b75dcd0d9d20686870487/docs/user-guide/settings.md#L159) limit point budgets to the continuous-dose MSM. The [checkout settings](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/settings.md#L159) explicitly add the smoothed curve. A-107 remains retired. The successful curve previews have null `peak_bytes`. No memory enforcement or exhaustion was tested.
- **Exposure ranking, line 8.** Using `cleverly.estimators.TMLE` and three candidates with two in-sample logistic learners gives six exact fits. The execution signature binds `keep_fits=True`. The planner signature rejects that keyword with the expected `TypeError`, as [documented](https://github.com/esbraun/cleverly-tmle/blob/5535a74b62a626d1de2b75dcd0d9d20686870487/docs/user-guide/rank-exposures.md#L184-L189). No ranking was executed. This does not test candidate order or memory labeling.
- **Irregular visits, line 9.** Both fit signatures bind the common arguments on 2,560 stretches. Never- and always-treated histories include 100 and 119 events respectively by the first horizon, 4.5. The second horizon is 7.5. Source returns a 60-fit upper bound, 460 candidate fits and a predicted 11,884,960 bytes. The [checkout guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/survival.md#L317-L321) describes that planner. The [release section](https://github.com/esbraun/cleverly-tmle/blob/5535a74b62a626d1de2b75dcd0d9d20686870487/docs/user-guide/survival.md#L251-L317) has no such instruction. The wheel exposes no callable planner and its fit signature omits `resolution` and `strict`. No absent method was called. These comparisons concern the two pinned texts. The deployed website was not checked.

## Earlier findings and the BRR qualification

Each selected record on lines 10–12 again reports available with `only=None` and no refusal. These fresh fixtures test the suggested settings. They do **not** pair the previous default errors with an override on identical data. The prior lines refer to the [source](runs/A-availability-resume/map-source.jsonl) and [wheel](runs/A-availability-resume/map-wheel.jsonl) maps.

| Prior → new line | Alternative tested on both builds | Preview per build |
| --- | --- | --- |
| 44 → 10 · Missing binary response, X51 | C-TMLE `strategy="oat", oat_design="per_arm"` | 70 exact, ten outer folds. The original alternative concerns point estimates. |
| 44 → 10 · Missing binary response, F21 | DR-TMLE `CrossFitting(enabled=False)` | ≤309, one outer fold |
| 47 → 11 · Continuous score | Riesz `q_bounds=(-1,1)` via `RieszTargeting` and flat keyword | Both 730 exact, ten outcome and 720 representer fits |
| 49 → 12 · BRR, 32 PSUs, 16 strata | DR-TMLE `reduced_crossfit="pooled"` | ≤616, two outer folds |

**EFA-126, BRR refusal guidance.** The earlier `replicates` default returned `DataError` on both builds. Its suggestion to collect more observations at the rare level cannot fix this particular design. The [PSU split](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/crossfit.py#L1391-L1399) caps folds at two for two positive-weight PSUs per stratum. Removing both leaves zero training rows for every arm regardless of how many observations those PSUs contain. [Foldwise DR](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/drtmle.py#L887-L902) needs three. The [post-draw check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_strata.py#L421-L438) inserts [generic rarity advice](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/crossfit.py#L137-L141). For this cap, explain the design constraint and offer pooled reduction with its different training dependence. Line 12 supports that planning route. The [independent review](reviews/A-BRR-adjudication.md) separates this error text from the EFA-095 catalog omission because correcting the listing leaves the refusal unchanged. Nothing here validates inference or generalizes to chance sparsity with three or more folds.

**EFA-097.** Lines 10–12 confirm on both builds that `available_methods` is callable on the identified effect and unavailable as a callable on the study. Both the [release](https://github.com/esbraun/cleverly-tmle/blob/5535a74b62a626d1de2b75dcd0d9d20686870487/docs/technical-reference/scope-and-refusals.md#L35-L39) and [checkout](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/scope-and-refusals.md#L35-L39) name the study. Use `study.identify(target).available_methods()`. The probe inspected callability and never invoked a missing attribute. EFA-096's clustered selector and derivative comparison remains separate.
