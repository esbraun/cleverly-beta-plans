# X142 audit evidence from X166 (g-formula and sequential baselines)

X166's estimators fit no continuous-treatment density at wide p: the sequential baselines and the
parametric g-formula take binary or categorical treatments. The parametric g-formula fits Gaussian
covariate models, not treatment densities. That leaves one point that bears on X142: the
longitudinal memory guard on the binned density route of an MTP fit.

| X142 chokepoint | evidence | verdict |
| --- | --- | --- |
| binned density with a parametric learner at wide p | With `treatment_learner=GLM()`, the guard predicts 0.30 to 0.32 times the traced peak in range: `LTMLE` and `SDR`, 5,000 and 20,000 units, 10 columns. `GLM.fit` holds about 4.5 copies of the pooled bin design; the scikit-learn logistic learner holds 0.3. | Major [X166-F8](../../external-review/library-audit-2026-12-06/findings/X166-F8.md), owner X166. Fix: a fitted `GLM` allowance (plan [`external-review/library-audit-2026-12-06/evidence/X166/fixes/F8/plan.md`](../X166/fixes/F8/plan.md)), measured on an 83-cell grid up to 20,000 units, width 17 and 140 bins. At 100k x 100 the binned `GLM` route is outside that box, so the guard names it an extrapolation. |

`GLM()` as the classifier ratio's learner was singular on the X106 law at 2,000 and 20,000 units, so
the allowance covers the binned route only.
