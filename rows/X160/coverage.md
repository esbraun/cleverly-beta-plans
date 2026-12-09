# X160 coverage

Pinned cleverly-tmle `main` 6547af18 (worktree `/tmp/x160w`). Each item: pass, a finding id,
pending (with what it waits on), or not applicable with the reason. Promise ids are in
[promises.md](promises.md); probes in [probes/](probes/), outputs in [probes/out/](probes/out/).
Findings live in the plan's
[findings folder](../../external-review/library-audit-2026-12-06/findings/README.md).

Surface: `rank_exposures`, `rank_exposures_plan`, `ExposureRankingResult` and its facades
(`exposure_ranking.py`, `_exposure_ranking_assessment.py`); `IdentifiedEffect.targeting_curve`,
`TargetingCurve`, `assess_score` (`targeting_curves.py`, `_pooled_targeting.py`).

## C1 Promise inventory

Pass: [promises.md](promises.md), 36 promises (R1 to R20 for exposure ranking, T1 to T16 for the
targeting curve and `assess_score`), each mapped to its probe. Sources: the rank-exposures and
conditional-effects user guides, the conditional-effects technical reference, the module and
class docstrings, the support rows the labels cite (`variable-importance` study, the targeting
curve rows), the refusal messages.

## C2 Correctness against the promise

| item | kind | verdict |
| --- | --- | --- |
| max-T step-down recomputed from the result's correlation and draws; BH recomputed; adjusted p monotone in rank, floored at the raw p, at most the single-step value (R2, R5, R8, R16) | exact | pass (p01: max diff 0.0 for both) |
| test statistic `norm.isf(p/2)` (R4) | exact | pass (p01, p21): the statistic is a little below the Wald ratio because p inverts the skew_t (continuous) or MOVER (binary difference) interval, the documented interval scale; every row reads `reference_df=None`, so the max-T refusal for t references never fires on the default |
| FWER of max-T under the global null, 200 replicates (R5) | asymptotic | pass (p03: max-T 0.055, BH 0.060, unadjusted 0.130 against 0.05 +- 0.046); a witness with real effects rejects (0.84) |
| Monte Carlo error of the adjustment about 0.002 at 10,000 draws (R6) | asymptotic | pass at a fixed order (p02, p01); across orders see the next row |
| ranking is a property of the candidates, not their order (R7, T5) | exact | [X160-F1](../../external-review/library-audit-2026-12-06/findings/X160-F1.md) (minor): psi and raw p identical over 24 orders, adjusted p moves by up to 0.010 (the draw columns follow entry order) |
| targeting curve identities: G(q) = q(TOC + ATE), AUTOC = mean TOC, Qini = mean q TOC on the all-ranks grid; TOC(1) = 0 with no interval (T1, T7) | exact | pass (p11: 2e-16, 5e-15, 3e-17) |
| every value a substitution from one pooled fluctuation; the score columns span the weight columns (T5) | exact | pass (p11: out-of-span 3e-15, score 2e-17) |
| `TargetingCurve.ate` is the fluctuation's constant column, so TOC = top mean - ATE exactly (T4) | exact | pass (p11). It differs from the effect's own ATE fit (0.856 against 0.864 in p11) as the `ate` docstring says; recorded, not a finding |
| random score gives TOC, AUTOC, Qini near 0; the true CATE matches the oracle values (T2, T3) | asymptotic | pass (p10, R = 200, n = 2,000, k = 3: random z -0.17 to -0.04, oracle z -0.01 to +0.10, coverage 0.93 to 0.98) |
| `assess_score` risk difference and calibration slope/intercept (T15) | asymptotic | pass (p18, R = 60: calibrated T slope 1.000, intercept 0.001; z means within the k = 3 limit; coverage 0.93 to 0.98) |
| invariances, ranking: row order, column order, index, names, covariate order, polars, candidate relabel, float32, category; a flipped binary candidate gives -psi (R18) | exact | pass (p07: 9e-16 or less; flipped arm differs by its own re-fit, 5e-05) |
| invariances, curve: index, names, columns, polars, a monotone transform of the score, arm relabel flips the sign; row order moves only the fold split (T14) | exact | pass (p17: 0 for the exact ones, 1e-15 with folds fixed; 3e-3 when the permutation moves the folds) |
| path agreement, ranking: `keep_fits=False` gives identical tables, frames and summaries (R14) | exact | pass (p06); its facades refuse each operation with a named `CapabilityError`, `validate()` reads `incomplete`, `replayability` reads `nothing` (p22) |
| path agreement, curve: `max_memory_bytes` never moves a draw; same `random_state` reproduces; `n_jobs` 1 against 2; another seed moves only the SE (T11) | exact | pass (p15) |
| plan counts the fits the run makes (R15) | exact | pass (p06: 8/8 in sample, 80/80 cross-fitted, 12/12 with missing outcomes; the plan makes no fit); scale cells 400/400 and 2,000/2,000 |
| nonzero witness for vanishing terms | exact | pass: the FWER witness with real effects (p03), the all-ranks grid that makes the area identities non-trivial (p11), the oracle score against a random score (p10), the sign flip under arm relabel (p07, p17) |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| candidate types: binary, 3-level, string, bool, category, float32; more than 20 levels; continuous; NaN; outcome as candidate; duplicate or empty candidates; single candidate; n = 20; one column under two names (R11, R13) | pass (p05; category and float32 in p07), except the role named in the error: X160-F4 |
| a bare string as `candidates` | [X160-F4](../../external-review/library-audit-2026-12-06/findings/X160-F4.md) (minor): split per character |
| non-default index, unicode and spaced names, polars input; the user's frame unchanged (R17) | pass (p05, p07, p09) |
| ties in the score: block average, `tie_share`/`tied_cut`, atoms read experimental (T10) | pass (p14) |
| grid and group edges, `n_half_samples`, `alpha` validation (T16) | pass (p16). `n_half_samples=2.5` runs rather than refusing; noted, not filed (no promise names the type) |
| fewer than 50 top rows, 50 to 199, 200 and more (T8) | pass (p13) |
| a row whose half-sample draws do not vary (T13) | pass (p16) |
| weights, clusters, missing outcomes on the ranking | pass (p05, p06): max-T refuses estimated weights and fewer than 40 clusters, BH runs experimental; missing outcomes plan and count 12/12 |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| documented refusals and their order (R10 to R13) | pass (p05), except the two below |
| `multiplier_seed` negative | [X160-F3](../../external-review/library-audit-2026-12-06/findings/X160-F3.md) (minor): passes the plan and the check, fails after every fit with a numpy error |
| a bad candidate named as a covariate | X160-F4 (minor) |
| curve refusals: non-`ConditionalContrast`, undeclared score kind, repeats, replicate weights, the same column as `compare=`, unknown `scale` (T12) | pass (p16) |
| `planned_fits` on the curve | recorded, not a finding: `ConditionalContrast.planned_fits` refuses (model needed); the ATE estimand's `planned_fits` gives the curve's count exactly (p20: 30 = 30). No promise says the curve has its own plan |
| warnings and global state | pass (p09) |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| `adjustment_support`: experimental below n = 4,000, off the 5-fold design, under BH; supported inside the measured envelope; the estimates' own labels stay separate (R9, R20) | pass (p04, p01) |
| near-constant outcome or treatment models and `class_weight` inside the envelope still read supported | pass on the support row's stated scope (p04): the row measures the configuration, not the learner's quality; no number moved |
| curve labels: two arms, cross-fitting, no weights, clusters or missing outcomes, 200+ top rows; the paired difference supported only for a continuous outcome (T9) | pass (p13) |
| pointwise against simultaneous: plot legend, summary, `to_frame` columns, sup-t critical value recomputed and between z and Bonferroni (T6) | pass (p12, p20); simultaneous coverage 0.950 against 0.825 for joint pointwise (p12, R = 40) |
| atoms and tied cuts read experimental (T10) | pass (p14) |

## C6 Scale

X145 harness, routes [probes/scale/x160_routes.py](probes/scale/x160_routes.py) (`rank`,
`curve`), n = 100,000, p = 100. `python -m harness table` leaves wall and overhead blank for these
routes; [probes/scale/table.py](probes/scale/table.py) builds
[records/table.md](probes/scale/records/table.md) from the records.

| item | verdict |
| --- | --- |
| R0 memory, default `keep_fits=True` | [X160-F2](../../external-review/library-audit-2026-12-06/findings/X160-F2.md) (blocker): 100 candidates stopped at 13.98 GB in the fit; 20 candidates peak 6.57 GB, 20.9 designs above the data; memory grows with m squared (p08). `keep_fits=False`: 0.97 GB and 1.34 GB |
| R0 overhead, wall and fit counts | pass: rank20 overhead 109 to 121 s, rank100-nokeep 759 s over 2,000 fits (7.6 s per candidate), both under max(2 min, 0.5 x R1 learner time) for any R1 learner time those fit counts imply; curve 26 s; counted equal planned |
| `rank_exposures_plan` cost (the former F6 candidate) | pass, recorded for X136: 21 s at 20 candidates, 126 s at 100, under the no-refit line max(60 s, 0.5 x fit wall) = 421 s. The plan prepares every candidate's design and drops it. Overhead is about 90% of wall at L0, 6.1 s per candidate at 20 and 7.6 s at 100 (wider designs); a small p19 profile shows design gathering and hashing; see `rows/X136/audit-evidence-X160.md` |
| R1 usability of the default (CatBoost) | pending: R1 runner, [brief-scale-R1.md](brief-scale-R1.md) (cells `R1-curve`, `R1-rank20`, `R1-rank20-nokeep`, `R1-rank100-nokeep`). Expected 20-candidate wall under 1 h; the 100-candidate run is informational, since the candidate count is a user choice and `rank_exposures_plan` states the fit count beforehand |
| R1 memory with CatBoost fits kept | pending: the same runner (`R1-rank20`) |

## C7 API consistency

| item | verdict |
| --- | --- |
| argument names against siblings (`random_state`, `n_jobs`, `max_memory_bytes`, estimator, folds) | pass (p05, p15) |
| result surface: `summary`, `to_frame`, `plot`, facades | pass (p01, p12, p20, p22). `TargetingCurve` has no `save` (p15); no promise offers one |
| labels match the docs | [X160-F5](../../external-review/library-audit-2026-12-06/findings/X160-F5.md) (nit): guide shows `ate[2 vs 0]`, engine prints `ate[2.0 vs 0.0]` |
| error text names the user's columns and roles | X160-F4 (minor) |
| global state: NumPy and Python RNG, warning filters, scikit-learn config, pandas options, `np.seterr`, loggers, matplotlib open figures | pass (p09, p20: no figure left open) |

## T5 Targeting curves, external scores and exposure ranking

| item | verdict |
| --- | --- |
| sup-t band recomputed; band at least the pointwise interval; labelled simultaneous | pass (p12, p20) |
| random score near 0; oracle score at the oracle value | pass (p10) |
| max-T against the global null and its recomputation | pass (p01, p03, p21) |
| invariance to candidate order with fixed folds | X160-F1 (minor) |
| external score: interval only for a declared external score; `assess_score` calibration | pass (p16, p18) |
| constant-basis projection and the heterogeneity test | not applicable here: they belong to the conditional-effect fits that X160 consumes, not to the curve or the ranking (another row's surface) |
| many candidates: fits kept per candidate (the row's extra focus) | X160-F2 (blocker) |
