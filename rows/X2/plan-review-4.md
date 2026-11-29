# X2 plan review 4 (rev 4)

**Verdict: amend then implement.**

Plans commit read: `5ef3b7a6` (`rows/X2/plan.md` rev 4), with the diff `2228183e..5ef3b7a6` and
review 3's remediation table. Code read: cleverly-tmle `305c37ce3`. This is a repeat review, so I
read only the fixes and the sections they touched. New scripts, each run from the cleverly-tmle
checkout with `.venv/bin/python`:

- `rows/X2/checks/r4rev_fayround.py`
- `rows/X2/checks/r4rev_t13.py`
- `rows/X2/checks/r4rev_repeats.py`

Counts: **0 blockers, 1 major, 3 minors, 1 nit.**

## Review-3 findings: are the fixes right?

| finding | status | note |
| --- | --- | --- |
| B1 (R) below the floor | **partly** | The design-level fix is right. 1.1 applies the family refusal to (R) on in-sample `TMLE` below `REPLICATE_DF_FLOOR`, in the data preflight, with code `inference_gap`, F28, and a text adapted from the registered measurement. 1.2 has a floor row and the jackknife-beside-replicates text names the floor. 2.3, section 7 and section 8 say the same. T19 has a 6-PSU case that refuses and a 16-PSU case that runs. But the floor reads the **design** df, while the shown-interval tier reads the **per-estimate** df. So a domain estimate below the floor still gets an interval (F1) |
| J1 route argument | fixed | The route argument (`route: Literal["jackknife", "refit"] \| None`, resolved by the callers) removes the early return for (R). It is specified for `tmle.py:1664`, `:1721` and `longitudinal/estimator.py:5856`, `:5894`. The texts are formatted from the route. The learner rule is placed correctly in the data function (`tmle.py:1703-1745`; longitudinal `:5879-5927`). Every remaining construction check runs for `"refit"`. Under (R) the fold-evaluation, fold-targeting and repeats checks are unreachable, and T19's mutation witness is the wrong case (F4) |
| M3 contrast-weighted $\|t_0\|$ | **partly** | $\tau=\sum_j\|\lambda_j\|\tau_j$ is right against `rule_thresholds` (`_score.py:430-449`, per column, in outcome units, compared with `\|P_nS_j\|·span`). The relative-rule form matches `relative_score` (`_score.py:158-162`). T13's opposite-sign witness cannot be found by the seed search the plan describes (F3) |
| M4 S1 declarations | fixed | U: a constant `strata=` gives bootstrap df $J-H=30$, and JK1 gives $J-1=30$. R0: the JKn arm declares `rscales=` 1/2 and `degf=31` ($62-31$), so neither the strata-or-degf row nor the rscale derivation refuses. T7 passes `strata=` |
| M5 S2 learner | fixed | `GLM(family="binomial")` takes a fraction in $[0,1]$ as quasi-binomial (`learners/glm.py:12-15`). `_node_task` gives `"regression"` before the horizon (`longitudinal/baselines.py:315-317`). `GLM` is one of `jackknife_learner`'s exact parametric classes (`cluster_jackknife.py:269-293`). The $Q_1$ comparison is stated |
| M6 Fay tolerance | **partly** | Matching within a tolerance is the right shape, and the 0.6-scaled witness reads as adjusted ($0.5\cdot0.6=0.3$, $1.5\cdot0.6=0.9$). But `1e-4` relative does not hold for weights rounded to the integer, which is T8's own witness (F2) |
| N12 | fixed | 5.1 now counts draws with at least one withheld refit |

## Checks with no finding

- **The jackknife's own refusal is unchanged.**
  - Rev 4 keeps every jackknife text and the family table for `route="jackknife"` (1.1, 8).
  - The callers at `tmle.py:1816` and `:3382-3383` resolve the route from `cluster_variance`, as
    they do today.
  - A rerun of `r3rev_gate.py` still prints the in-sample family text for
    `TMLE(cross_fit=False, cluster_variance="jackknife")` and the repeated-split text for
    `cross_fit=True, repeats=2`.
  - T19 cites `test_cluster_jackknife.py:683-690` and `:731-738` for the unchanged texts.
- **LTMLE without a floor.** `JACKKNIFE_FAMILY_REFUSALS` holds only `tmle_in_sample` and
  `tmle_stacked` (`cluster_jackknife.py:132-153`), so the longitudinal jackknife is not refused by
  measurement. "No family entry, so the floor does not apply" is consistent with it.
- **T19's floor case can fail.**
  - JK1 on 6 PSUs has df 5, below either floor value (15 or 31), so it refuses.
  - With the floor check dropped, nothing else in 1.2 refuses a GLM in-sample fit on 6 groups, so
    the fit runs and the mutation is caught.
- **The floor text.** It names `replicate_variance='refit'`, both registered studies, code
  `inference_gap` and F28, with the alternative `'linearized'`. It holds for BRR or Fay below the
  floor too, because its last sentence rests on what S1 measures, not on JK1.
- **S2 cells under BRR refits.** With the GLM aliasing a column that is zero on the weighted fit
  rows (`glm.py:27-29`), a half-sample that empties a $(V,S)$ cell zeroes only rows of weight
  0. So it neither raises nor moves the replicate estimate.

## New findings

### F1. major: the floor reads the design df, but the interval tier reads the per-estimate df, so (R) still shows an interval below the floor for a domain estimate

Evidence.

- 1.1 (plan.md:202-206) checks "the resolved design df" once, in the data preflight
  (`_refit_floor_refusal(data)`).
- 3.4 sets each estimate's `reference_df` to `replicate_df` "over the curve's non-zero rows"
  (plan.md:629-630). It also sets `dependence="replicate_below_floor"`, a **shown** interval with
  an added sentence, when "the fit's smallest per-estimate df" is below `REPLICATE_DF_FLOOR`
  (plan.md:680-683, :693-695).
- (R) admits baseline strata. They are not among the jackknife's construction checks
  (`tmle.py:1667-1685`), and 1.1 lists them as an (L) reach without excluding them from (R). A
  stratum estimate's curve is zero outside its stratum (`_strata.py`, `embed_stratum_curve`).
  So on a 32-PSU JK1 or JKn design, a baseline stratum defined by a PSU-level covariate held by 6
  PSUs passes the preflight at design df 31. The stratum estimate then carries df 5 and
  `replicate_below_floor`.
- That estimate's replicates are, in effect, the delete-one-PSU jackknife of the stratum
  parameter on 6 PSUs. This is the configuration 2.3 now says the registered measurement still
  governs ("Below them the registered measurement stands").
- Under bootstrap the two df also differ on the design itself. The preflight reads the structural
  df, while the reference uses $\nu_{\rm eff}=(1/\text{df}+1/(R-1))^{-1}$. At df 15 and $R=50$,
  $\nu_{\rm eff}=11.5$, so the fit passes the preflight and is then labelled below the floor.

Remediation.

- Make the floor and the tier read one df: the smallest per-estimate df, $\nu_{\rm eff}$ for the
  bootstrap.
- In the preflight, compute `replicate_df` over each declared baseline stratum's rows as well as
  over the design. The stratum masks are read before any learner (`_strata.py` module docstring).
  Refuse with the floor text, naming the stratum.
- As a backstop after the fit, give any (R) estimate on in-sample `TMLE` whose df is below the
  floor a withheld status instead of `replicate_below_floor`. That makes `replicate_below_floor`
  an (L)-only tier there.
- Add a T19 case: a baseline stratum on 6 of 32 PSUs under `replicate_variance="refit"` refuses
  or withholds. The mutation "check the design df only" must fail it.

### F2. minor: integer-rounded weights break the `1e-4` relative Fay tolerance, which is T8's own witness

Evidence.

- 3.1 says rounding leaves relative errors "near `1e-5`". For integer rounding that holds only
  for very large weights.
- $m=w_r/w$ carries both roundings, so its relative miss is up to about $0.5/w_r+0.5/w$, which is
  $1.5/w$ at $w_r=\rho w$.
- `r4rev_fayround.py` rounds unadjusted Fay columns ($\rho=0.5$, lognormal weights). The largest
  miss is $1.4\times10^{-1}$, $1.0\times10^{-2}$, $2.2\times10^{-3}$ and $2.0\times10^{-4}$ at
  median weights 50, 500, 5,000 and 50,000. Every integer-rounded file reads as **adjusted**.
  Two-decimal rounding passes only from a median weight of about 5,000.
- So T8's witness "weights rounded to the integer (reads as unadjusted, groups recovered)" fails
  at any ordinary weight scale. Q5's "including rounded agency files" is false for them.
- No relative tolerance separates the two cases. Integer rounding at $w\approx500$ misses by
  $10^{-2}$, while 3.1 puts a typical adjustment at "more than `1e-3`". The direction is safe,
  because the file then needs `id=` and `degf=`.

Remediation.

- Match on the weights' own precision rather than a ratio. Take $u$ as the rounding unit, the
  largest power of ten that divides every positive full-sample and replicate weight (1 for
  integer files, 0.01 for two decimals), with the tolerance as the fallback for unrounded
  floats. Then $w_r$ unadjusted means $|w_r-t\,w|\le\tfrac u2(1+t)$ for $t\in\{\rho,2-\rho\}$.
- Under `combined=False` the multipliers are given directly, so keep the relative test there.
- State T8's witness weight scale. Add a witness at median weight 500 rounded to the integer.

### F3. minor: T13's opposite-sign witness cannot be found by a seed search on the default solver

Evidence.

- Under `stopping="scaled_var"`, each outer iteration of the logistic fluctuation runs an inner
  Newton solve to `min(tol, 1e-12)` (`iterative.py:700-706`). After one iteration the score is at
  rounding level.
- `r4rev_t13.py` runs 300 seeded in-sample fits of the mean submodel ($n=600$, 62 units). With
  no step bound the median $|\text{score}_j|/\tau_j$ is 0 in both arms, and no seed has either
  arm at 0.9 or above. A single fit read directly (seed 0) has scores $-1.1\times10^{-17}$ and
  $9.8\times10^{-18}$ against thresholds $8.0\times10^{-3}$ and $6.4\times10^{-3}$, after one iteration.
- Only a bounded step leaves residuals near the thresholds. With `step_bound=0.01`, 4 of 300 seeds
  have both arms at 0.9 or above with opposite signs. With `step_bound=0.05`, none do.
- T13 as written ("a seeded frame searched in the test's fixture") therefore finds no frame on
  the default solver. The mutation $\tau=\mathrm{sd}(\mathrm{IC}_{\text{ate}})$-based would then
  pass unseen.

Remediation.

- Build the witness with `step_bound` small (for example 0.01) under `scaled_var`, on a seed
  that `r4rev_t13.py`-style search finds at plan time, recorded in the fixture.
- Also unit-test the bound on a hand-built estimate whose per-column residuals are set at
  $\pm0.95\,\tau_j$. That test does not depend on the solver.
- Say that the check runs only on converged fits. A fit that stopped at `max_iter` already warns,
  and calling its $t_0$ excess a wiring defect misleads.

### F4. minor: under (R) three construction checks are unreachable, T19's mutation witness is the wrong case, and overlapping texts have no order

Evidence.

- Every route check that needs a split is dead under (R): fold evaluation, fold targeting
  (`targeting_scheme == "fold" and self.cross_fit`, `tmle.py:1672`) and repeats.
  - `repeats>1` needs `cross_fit=True` (`r4rev_repeats.py`: `cross_fit=False, repeats=2` raises
    `MethodConfigurationError` at construction).
  - 1.2 refuses (R) with `cross_fit=True` by its own row.
- T19's mutation column says that gating on `cluster_variance` alone lets "the repeats=2 fit"
  run. It does not: the `cross_fit=True` row refuses it, and that text also names
  `replicate_variance='refit'`. The mutation is still caught by the learner, DR-TMLE, SDR, IPSI
  and EP cases, so this is a wrong citation, not a blind gate.
- Several conditions now have two texts, and the plan does not say which fires first:
  - T19's `repeats=2` case: the route's repeated-split text or the `cross_fit=True` row.
  - `n_bootstrap>0` under (R): the route's `n_bootstrap` template, which runs at construction,
    or 1.2's `n_bootstrap` beside `replicates=` row, which is a different text.
  - LTMLE `variance="policy_weighted"` under (R) (PR 2): the route's "both replace" text
    (`longitudinal/estimator.py:5865-5875`, `invalid_declaration`) or 1.2's policy-weighted row
    (`inference_gap`). The two differ in code as well as text.
- T19's 16-PSU case runs only while `REPLICATE_DF_FLOOR` is 15. If S1's df-15 rows are red and
  the floor becomes 31 (5.1), the case refuses and T19 fails.

Remediation.

- State the order: the 1.2 replicate rows (`cross_fit=True`, `n_bootstrap`, `policy_weighted`)
  run before the route checks, or the route skips those three under `"refit"`.
- Drop `repeats=2` from T19, or expect the `cross_fit` text.
- Cite DR-TMLE or the non-parametric learner as the mutation witness.
- Build the passing case from `REPLICATE_DF_FLOOR + 1` PSUs.

### F5. nit

- 1.1 should say explicitly that the configuration function skips `jackknife_family_refusal`
  under `route="refit"`, and that `_refit_floor_refusal` replaces it. As written, the call sits
  in the configuration function (`tmle.py:1687-1691`) and the route change does not move it.
  Without the skip, `cross_fit=True` under (R) returns the stacked-family text before the
  `cross_fit` row.
- For `type="other"` and for JKn or bootstrap without `strata=`, the floor reads the declared
  `degf=` unchecked. Capping it at the positive-weight groups minus one, a true bound on any
  replicate rank, costs nothing.
- In 2.2, define $\lambda$ as the gradient of the estimate in the column means. That is
  $(1,-1)$ for an ATE, $(1/\psi_1,-1/\psi_0)$ for the `rr` log curve, and 1 on a contrast
  submodel's column. Calling it "contrast weights" leaves the ratio routes unstated.

## Remediation (plan rev 5, 2026-11-29)

| finding | outcome | sections changed | reason for any rejection |
| --- | --- | --- | --- |
| F1 | adopted | 1.1 (one estimate df, `estimate_df`, used by the floor, the reference and the support tier; a preflight over the design and over each declared baseline stratum; a stamping backstop with the new withheld status `replicate_refit_floor_plugin`; `replicate_below_floor` is (L)-only on point TMLE); 3.3 (`estimate_df`, $\nu_{\rm eff}$ for the bootstrap); 3.4 (status, reference, tier); 6.3; T19 (a 6-PSU stratum refuses, a 6-PSU domain withholds; mutation "design df only") | none |
| F2 | adopted | 1.1 *Groups* item 3; 3.1 `fay_adjusted` (a match on the weights' own rounding unit $u$, $|w_r-t\,w|\le\frac u2(1+t)$; `1e-4` relative under `combined=False`; why a passing adjustment cannot flip the pattern); T8 (median-500 integer and median-5,000 two-decimal witnesses; the ratio-tolerance mutation); Q5 | none |
| F3 | adopted | 2.2 (the check runs on converged fits only); T13 (a solver-free hand-built witness at ±0.95 and ±1.05 τ_j, plus an end-to-end fit with `step_bound=0.01` on a seed recorded in the fixture) | none |
| F4 | adopted | 1.1 *Order* (the 1.2 rows for `cross_fit`, `n_bootstrap` and `policy_weighted` run first; the route skips its duplicates; the split checks are unreachable under (R)); 1.2 `n_bootstrap` row; T19 (no `repeats=2`; DR-TMLE and the non-parametric learner as the mutation witnesses; a passing case at `REPLICATE_DF_FLOOR + 1` PSUs) | none |
| F5 | adopted | 1.1 (the configuration function skips `jackknife_family_refusal` under `"refit"`, and `_refit_floor_refusal` replaces it); 3.3 (`degf=` capped at the positive-weight groups minus 1); 2.2 ($\lambda$ defined as the gradient in the column means, with the `rr` and contrast cases) | none |

Sizing unchanged. No new check scripts.
