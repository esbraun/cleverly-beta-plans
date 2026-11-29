# X2 plan review 3 (rev 3)

**Verdict: amend then implement.**

Plans commit read: `2228183e` (`rows/X2/plan.md` rev 3, `size.py`, `checks/r3_refit.py`,
`checks/r3_s2law.py`), with the diff `0d435dd3..2228183e` and review 2's remediation table. Code
read: cleverly-tmle `305c37ce3`. This is a repeat review: only the fixes and the sections they
touched were read. The new script is `rows/X2/checks/r3rev_gate.py` (run it from the cleverly-tmle
checkout with `.venv/bin/python`).

Counts: **1 blocker, 1 major, 4 minors, 1 nit.**

## Review-2 findings: are the fixes right?

| finding | status | note |
| --- | --- | --- |
| N1 df under PSU-level calibration | fixed | The per-type structural df is right. BRR's zero-indicator rank is rank$[1,h_1..h_L]-1=L$ at any $R\ge L+1$. JKn and the $m_h=n_h-1$ bootstrap have multiplier rank $G-H+1$, so each equals `survey`'s rank `degf` when unadjusted. Calibration multiplies positive weights by positive factors, so the zeros stay put. Reran `r2_psucal.py` (`df cal (plan rule) 6 / 11`, `zero-pattern-indicator rank-1 4 / 8`) and `r2_psucal_jkn.py` (`L=15 R=30 ... 22`). T7's PSU-level witnesses fail under the multiplier-rank mutation (6, 11, 22 against 4, 8, 15). Its unit-level witness fails under the rev-2 rule, which refuses, and under the bare rank rule, which gives 7 (`calib_rank.py`). The new `strata=` requirement breaks two S1 declarations (M4) |
| N2 X54 precedent | **partly** | The precedent is now stated correctly, and the measurement supports (R) at S1's sizes. But (R) is admitted at every size, so a JK1 refit reopens the refused jackknife at 6 clusters (B1). The `measured=False` wiring does not do what 1.1 says (J1) |
| N3 penalty in T18 | fixed | |
| N4 S2 controls | fixed | Reran `r3_s2law.py`: `cV=2.0 cS=1.0: iid/str 0.721  cl/str 1.141`, along with the other two rows of 5.2's table. The plan's law matches the script term for term ($0.2c_VA_1(2V-1)$ is the script's `a1*0.4*(2v-1)*cV/2`, and $S$ and $P(V)$ agree after the index shift). The oracle curve is right: $Q_1=\sum_l p(l)\,q_2(l)$ at $A_2=a$, with $D$ the two-time-point EIF. Every node lies inside `BinaryCellLogistic`'s class: $g_1$ and $Q_1$ are saturated over 8 and 16 cells, and $g_2$ and $Q_2$ need only main effects and two-way interactions (three terms: $A_1V$, $A_2V$, $A_2S$). The learner's target type is unstated (M5). `jkn_with_jk1_constants`: the JKn and JK1 forms share the same squared deviations and differ only in their constants, so the ratio is exactly $\sqrt{(61/62)/(1/2)}=1.403$ on every draw, under (L) and (R). That makes it reachable and law-free. `size.py`: every S2 control passes with probability 1.0 |
| N5 stopping rules | **partly** | Adding the rule widening to the replicate half-width is right. The new $\tau$ check does not hold for a combined estimand (M3) |
| N6 T4 mutation | fixed | |
| N7 T8b | fixed | |
| N8 folds | fixed | 1.1, 2.4, 3.4, T9 and Q6 now agree |
| N9 orders | fixed | Jackknife types: $\text{scale}\sum_r\ell_r\rho_r=J\cdot J^{-1}J^{-2}=J^{-2}$, relative $J^{-1}$. Half-sample types: $J^{-3/2}$, relative $J^{-1/2}$. Both are right as upper bounds. Krewski-Rao is now described by what was read |
| N10 adjusted Fay | fixed | Exact multiplier matching is too strict for rounded files (M6) |
| N11 nits | fixed | `jackknife_learner` is at `cluster_jackknife.py:269`. No floored $\nu_{\rm eff}$ remains (grep finds no `floor(1` or `lfloor`) |

## Checks with no finding

- **G1's withheld-refit tolerance.** `size.py` prints `up to withheld share 0.0350 / 0.0250 / 0.0150` at coverage 0.95 / 0.94 / 0.93. $g_1(R,\text{cov}\cdot(1-s))$ is the right model when a withheld draw counts as a miss. The pilot rule is consistent with the 0.93 worst case. With 400 pilot draws, zero withheld gives a one-sided 99% upper end of $1-0.01^{1/400}=0.0114<0.015$, and a single withheld draw excludes the type. That is strict, but it errs in the safe direction.
- **The measurement in `r3_refit.py`.**
  - It refits with $w\cdot m_r$ and keeps zero-weight rows, as 3.4 specifies.
  - It uses the package's own `refit_withheld(e.inference)`, the same call as `cluster_jackknife.py:621`.
  - Its constants are right: BRR $1/R$; Fay $1/(R(1-\rho)^2)$; JKn rscale $1/2$ at $R=2L$.
  - A small rerun (`run A15 901 60`, 1 min 58 s) printed `(R) BRR: SE/SD 0.935 ... withheld refits 0`, Fay 0.924 and JKn 0.923, against (L) 0.917 on the same 60 draws. A 60-draw SD carries about ±0.09 of noise, so this agrees with the plan's 1,200-draw figures, and no refit withheld.
  - The rows per refit that 2.3 cites (300 / 580 / 600, against 50 in X54's study) are right.
- **The jackknife itself keeps its refusal.** `measured` defaults to `True`, the jackknife's callers (`tmle.py:1816`, `:3382`) are unchanged, and `tests/unit/test_cluster_jackknife.py:683-690` and `:731-738` already pin the family table. `r3rev_gate.py` confirms that `TMLE(cross_fit=False, cluster_variance="jackknife")` still raises the in-sample text.
- **Locators.** All match the code:
  - `cluster_jackknife.py:134-153` (the table) and `:551-575` (`refit_withheld`);
  - `tmle.py:1687-1691` (the family call);
  - `fluctuation/_score.py:433-449` (the thresholds);
  - `data/validate.py:568-583`.

## New findings

### B1. blocker: (R) on in-sample `TMLE` is admitted at every size, so a JK1 refit returns the interval the measured jackknife refusal withholds

Evidence.

- 1.1 (plan.md:179-185) skips `jackknife_family_refusal` for (R) unconditionally. The only size rule is that "no (R) row registers below `REPLICATE_DF_FLOOR`" (2.3, plan.md:405-407).
- Below the floor, 3.4 (plan.md:636-639, :649-651) sets `dependence="replicate_below_floor"`, which adds a sentence to a **shown** interval. It is the same mechanism as the cluster `below_floor` tier (`_support.py:1969-1972`, `record.interval == "shown"`), and it neither withholds nor refuses.
- By the plan's own T18, (R) with JK1 columns equals the delete-one-cluster refits to `rtol=1e-10` (`r2_t18.py`: 2.4e-15). The JK1 constants $(J-1)/J$ are the jackknife's. 1.2 (plan.md:213) tells the user exactly this: "A JK1 or JKn replicate design with replicate_variance='refit' is the delete-one-PSU jackknife refit".
- So `CausalData(..., replicates=<JK1 deletions of 6 clusters of 10 rows>)` with `replicate_variance="refit"` returns an interval on t(5) for the configuration that `few-cluster-floor-tmle` measured as not non-inferior: about one draw in ten withheld, and a 99% lower end of $-0.07$ against a margin of $-0.03$ (`cluster_jackknife.py:137-145`).
- 2.3's argument ("does not bind at S1's sizes") supports only designs at or above the df and PSU sizes S1 measures. The refusal is a registered measurement, so it is weakened by an alternate route to the same estimator, not reopened by new evidence.

Remediation.

- Make the exemption conditional on the measurement that justifies it. Under (R) on in-sample `TMLE`, apply the family refusal unless the resolved design df is at least `REPLICATE_DF_FLOOR`. Then (R) below the floor refuses with the registered F28 text, adapted to name `replicate_variance='refit'`. Cross-fitted TMLE is already refused under (R).
- Replace the boolean `measured` with the resolved df, for example `_refit_configuration_refusal(df)`. The df is known only after `resolve_replicates`, so this check runs in the data preflight, not at construction.
- Add a T19 case: JK1 columns of 6 PSUs under `replicate_variance="refit"` refuse with code `inference_gap`, F28. At df ≥ floor the same fit runs.
- Remove 1.2's "is the delete-one-PSU jackknife refit" redirect, or qualify it with the floor.
- State in 2.3 and in the method-page sentence (section 7) that (R) on point TMLE ships only at or above the floor S1 measures.

### J1. major: `measured=False` cannot make `_jackknife_configuration_refusal` run its checks for (R), and the learner rule is not in that function

Evidence.

- Both jackknife refusal functions return `None` first whenever `cluster_variance != "jackknife"` (`tmle.py:1664`, `:1721`). The longitudinal one does the same (`longitudinal/estimator.py:5856`, `:5894`).
- A (R) fit keeps `cluster_variance="influence_curve"`, because 1.2 refuses the jackknife beside `replicates=`. So a keyword that only skips the family table returns `None` before any construction check runs.
- `r3rev_gate.py` prints `{'cross_fit': True, 'repeats': 2} default cluster_variance -> None`, where the same configuration under the jackknife raises the repeated-split refusal.
- 1.1 (plan.md:183-184) says the `measured=False` call "runs the learner and construction checks". But the learner rule (`jackknife_learner`, the continuous-treatment refusal) is in `_jackknife_data_refusal` (`tmle.py:1703-1745`), not in the configuration function.
- Every text those functions return names `cluster_variance='jackknife'`. `JACKKNIFE_LEARNER_REFUSAL` (`cluster_jackknife.py:104-111`) is one, and the n_bootstrap text at `tmle.py:1693-1700` is another. 1.2's (R) rows promise adapted texts that name `replicate_variance='refit'`.
- T19 would catch the result at implementation, but the plan's design does not produce it.

Remediation.

- Specify the reuse as a route argument rather than a skip flag, for example `route: Literal["jackknife", "refit"]` on both functions, or a shared `_refit_coverage_refusal(route, data, df)`.
- The gate reads `cluster_variance == "jackknife"` or `replicate_variance == "refit"`.
- The refusal texts are formatted from the route.
- The family table applies per B1.
- Apply the same change to `longitudinal/estimator.py:5847-5927` for PR 2 (no family entry, but the same gate).
- Fix 8's sentence to match.

### M3. minor: the $\tau$ check "any converged fit under any rule meets it" is false for a combined estimand

Evidence.

- `rule_thresholds` (`fluctuation/_score.py:430-449`) bounds each **score column** separately: `sd_j` is the SD of column $j$'s per-unit influence, and `sample_size` sets $1/n_u$ per column.
- An ATE's $t_0$ is $\bar\epsilon_1-\bar\epsilon_0$, so a converged fit allows $|t_0|$ up to $\tau_1+\tau_0$.
- 2.2 (plan.md:330-335) sets $\tau$ from $\mathrm{sd}(\mathrm{IC}_{\text{ate}})$, which can be far below $\mathrm{sd}_1+\mathrm{sd}_0$ when the arm curves share a strong plug-in term. Under `sample_size` it is $1/n_u$ against an allowed $2/n_u$.
- So T13's `stopping="scaled_var"` case can warn on a correctly converged fit, and the stated reading of a warning as a "wiring defect" fails.

Remediation. Take $\tau=\sum_j|\lambda_j|\tau_j$ from the fit's own per-column thresholds, with the estimate's contrast weights $\lambda$, times a stated slack (for example 1.01). On the default rule, use the relative tolerance. Build T13's witness so that the per-column residuals sit near their thresholds with opposite signs.

### M4. minor: the new `strata=`-or-`degf=` rule refuses two S1 declarations as written

Evidence.

- 1.2 (plan.md:209) now refuses JKn and the bootstrap without `strata=` and without `degf=`.
- Cell R0 (plan.md:804) is "as B31, no `strata=`" with a (L) JKn arm. Without `strata=`, JKn also has no derived rscales (1.1 *JKn rscales*). Cell U (plan.md:802) has a bootstrap arm on "one stratum", with no `strata=` stated.

Remediation. Have R0's JKn arm declare `rscales=` and `degf=31`, so that only the folds lack strata. Have U declare a constant `strata=` column. Say in T7 that its uncalibrated JKn and bootstrap entries pass `strata=`.

### M5. minor: S2's `BinaryCellLogistic` must fit a fractional target at the first sequential regression

Evidence. LTMLE fits every node before the horizon as a `"regression"` task (`longitudinal/baselines.py:315-317`). The first sequential regression's target is the targeted $Q_2$ at $A_2=a$, which lies in $(0,1)$. A classifier-style logistic (sklearn `LogisticRegression`) refuses a continuous target. 5.2 (plan.md:935-945) says only that the learner "fits a saturated logistic regression".

Remediation. Specify it as a quasi-binomial (fractional-logit) regressor: the package `GLM(family="binomial")` on the cell design, or an equivalent declared-parametric class. Say that the 200,000-row specification check compares the $Q_1$ node against the true $Q_1=\sum_l p(l)\,q_2(l)$.

### M6. minor: matching Fay multipliers to `1e-9` relative classifies every rounded agency file as adjusted

Evidence. With `combined=True`, $m=w_r/w$. Published weights are rounded (to the integer or to two decimals on weights in the thousands), which gives relative errors near $10^{-5}$ or more, far above `1e-9` (1.1 *Groups* item 3, plan.md:124-125; `fay_adjusted`, 3.1). An unadjusted, rounded Fay file therefore meets the adjusted-Fay refusal and must declare `id=` and `degf=`. That is the safe direction, but it contradicts Q5's statement that unadjusted Fay reads its groups from the pattern.

Remediation. Match within a stated rounding tolerance, such as `1e-4` relative, or the half-unit of the weights' recorded precision. Separately, flag a multiplier that falls on the wrong side of 1 as adjusted. Add one T8 witness with rounded weights.

### N12. nit

5.1 (plan.md:859) says "the pilot counts withheld refits", while the share G1 tolerates is a share of **draws** with at least one withheld refit (the $(1-s)$ model). `r3_refit.py` reports both. Say "draws with a withheld refit". A per-refit share is up to $R$ times smaller and would pass the 0.015 rule wrongly, though G1 itself would still fail the cell.

## Remediation (plan rev 4, 2026-11-29)

| finding | outcome | sections changed | reason for any rejection |
| --- | --- | --- | --- |
| B1 | adopted | Summary; 1.1 (the family refusal applies to (R) on in-sample TMLE below `REPLICATE_DF_FLOOR`, checked in the data preflight by `_refit_floor_refusal(data)`, with the floor text, `inference_gap`, F28); 1.2 (a new floor row; the jackknife-beside-replicates redirect now names the floor); 2.3 (the measurement supports only S1's sizes); 7 (method page and `inference.md` sentence); 8; T19 (6 PSUs refuse, 16 run) | none |
| J1 | adopted | 1.1 (a `route: Literal["jackknife", "refit"]` argument on `_jackknife_configuration_refusal` and `_jackknife_data_refusal`, and on the longitudinal pair in PR 2; the gate reads either option; texts are formatted from the route; the learner rule is in the data function); 8; T19 (texts name `replicate_variance='refit'`; the mutation gates on `cluster_variance` alone, after `r3rev_gate.py`) | none |
| M3 | adopted | 2.2 ($\tau=\sum_j|\lambda_j|\tau_j$ from the per-column thresholds, with slack 1.01; the relative tolerance under the default rule); T13 (an opposite-sign witness near the thresholds, with mutations) | none |
| M4 | adopted | 5.1 cells U (a constant `strata=`) and R0 (JKn declares `rscales=` and `degf=31`); T7 (the JKn and bootstrap entries pass `strata=`) | none |
| M5 | adopted | 5.2 (`BinaryCellLogistic` fits with the package `GLM(family="binomial")`, which takes fractional targets as quasi-binomial, `learners/glm.py:12-14`; the specification check compares $Q_1$ against $\sum_l p(l)\,q_2(l)$) | none |
| M6 | adopted | 1.1 *Groups* item 3, 3.1 `fay_adjusted` (`1e-4` relative tolerance; a move across 1 cannot match either value); T8 (a rounded-weights witness and a 0.6-scaled PSU witness); Q5 | none |
| N12 | adopted | 5.1 (the pilot counts draws with at least one withheld refit) | none |

Sizing unchanged; `size.py` was not edited. No new check scripts.
