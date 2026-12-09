# X160 promises (C1)

Pinned library commit: cleverly-tmle `6547af18`. Sources are paths in that tree. Abbreviations:
UG-RE = `docs/user-guide/rank-exposures.md`, VM = `docs/technical-reference/validation-methods.md`
("Exposure ranking"), UG-CE = `docs/user-guide/conditional-effects.md`, TR-CE =
`docs/technical-reference/conditional-effects.md` ("External scores", "Targeting curves"),
ER = `src/cleverly/exposure_ranking.py` docstrings, ST = `src/cleverly/study.py` docstrings.

## rank_exposures

| id | promise | source | check |
| --- | --- | --- | --- |
| R1 | One row per non-reference level against the lowest level, named `ate[<k> vs <ref>]` | UG-RE, ER | probe p01 |
| R2 | Rows are sorted by adjusted p-value | UG-RE, ER | p01 |
| R3 | Default `adjust_for_other_candidates=True`; other candidates join the covariates; shown in `adjustment_set` | UG-RE, ER | p01 |
| R4 | Tests are two-sided on the native null; statistic `norm.isf(p/2)` | ER | p01 (recompute) |
| R5 | Max-T is a studentized step-down that controls FWER; correlation from influence curves; adjusted p monotone in rank and floored at the raw p | ER, VM | p01 (recompute), p03 (FWER under global null) |
| R6 | `multiplier_draws=10_000`, `multiplier_seed=0`; Monte Carlo error about 0.002 | UG-RE | p02 |
| R7 | Ranking is a property of the candidates, not their order (T5: invariant to candidate order, fixed folds) | README T5 | p02 |
| R8 | `adjustment="bh"` gives BH adjusted p, always experimental | UG-RE, VM | p01 |
| R9 | `adjustment_support` reads experimental for n<4000; supported only in the measured envelope | UG-RE, ER | p04 |
| R10 | Max-T refuses `weights_estimated=True` and fewer than 40 clusters; BH runs | UG-RE, VM | p05 |
| R11 | Data must be pandas or polars; candidates at most 20 levels, no NaN; continuous candidate refused; outcome cannot be a candidate; duplicate/empty candidates refused; `multiplier_draws<1000` refused | UG-RE, VM | p05 |
| R12 | Refusal order is the documented one (protocol, candidates check, folds, per candidate, max-T) | VM | p05 |
| R13 | Post-fit refusals: zero variance, singular correlation | VM | p05 |
| R14 | `keep_fits=False` gives identical estimates, adjusted p and table; fits/diagnostics/sensitivity refuse | UG-RE | p06 |
| R15 | `rank_exposures_plan` counts the fits `rank_exposures` will run | UG-RE, VM | p06 (counted learner fits) |
| R16 | Result records method, error_rate, correlation (read-only, entry order), draws, seed | VM | p01 |
| R17 | Does not mutate the user's frame | README C3 | p05 |
| R18 | Invariant to row order (up to fold assignment), column order of frame, index, column names; pandas vs polars equal | README C2 | p07 |
| R19 | Ranking 100 candidates holds memory proportional to what is needed (C6 extra focus) | README X160 scope | p08 |
| R20 | The support column appears only if some estimate is experimental | UG-RE | p01 |

## targeting_curve / assess_score

| id | promise | source | check |
| --- | --- | --- | --- |
| T1 | TOC(q) = mean effect among top q minus ATE; G(q) = q(TOC+ATE); AUTOC and Qini are the documented weighted averages | ST, TR-CE | p10 (oracle) |
| T2 | TOC/AUTOC/Qini of a random score are near 0 | README T5 | p10 |
| T3 | TOC/AUTOC/Qini of the true CATE match the oracle closed form | README T5 | p10 |
| T4 | `TargetingCurve.ate` equals the fluctuation's ATE column exactly, so TOC = top mean - ATE | TR-CE | p11 |
| T5 | Each value is a TMLE substitution from one pooled fluctuation | TR-CE, ST | p11 |
| T6 | Intervals are half-sample bootstrap, labelled pointwise; the band is sup-t over the grid and labelled simultaneous | ST, TR-CE | p12 (recompute critical value, band >= pointwise) |
| T7 | At q=1 TOC=0 with no interval | UG-CE | p12 |
| T8 | Fewer than 50 top rows: no interval and no band at any fraction; 50-199 rows experimental | UG-CE, TR-CE | p13 |
| T9 | Supported requires two arms, cross-fitting, no weights/clusters/missing outcomes, 200+ top rows; paired difference supported only for continuous outcome | UG-CE, TR-CE | p13 |
| T10 | Ties take the block average; tie_share/tied_cut reported; atoms read experimental | TR-CE | p14 |
| T11 | `max_memory_bytes` never changes a draw or B; `random_state` reproduces | ST, TR-CE | p15 |
| T12 | Refuses non-ConditionalContrast, undeclared score kind, repeats>1, replicate weights | ST | p16 |
| T13 | A row whose half-sample draws do not vary (SE <= 1e-12) withholds | TR-CE | p16 |
| T14 | Invariant to row order (score ties aside), index, column names; arm relabel flips sign | README C2 | p17 |
| T15 | assess_score: risk difference negative when the score beats the constant; calibration slope 1 / intercept 0 for a calibrated score | ST | p18 |
| T16 | Grid validation: increasing, in (0,1]; group edges must lie on the grid | ST | p16 |
