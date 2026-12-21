amend then implement

X216 rev 1 at plans 22ef2de28fe0, library e016075d85e. Blocker 1, major 0, minor 0, nit 0.

| Claim | Verdict |
| --- | --- |
| Licensing grids and outputs | No finding. Checked §0 against the cited declarations, adjudication and generated evidence. T21 has the natural mean, uncapped +0.25 and +0.5 capped at 3 means and both differences from natural, with R comparisons. The 20-bin calibration targets only the capped difference (`shift_policy_properties.py:49,60,93–104,190–200,273–279`, `intervention_study_helpers.py:17`). Removing the cap is a control. The learned arm measures all means and natural comparisons at 1,200 draws, calibrates only the differences at 19,600 and gives no license from the oracle or in-sample arm. |
| Fixed map, identification, curve, remainder | No finding. Integration against the shifted law converts the plug-in error to the true ratio times regression error. The residual term subtracts the estimated ratio times that error. No reduced regression on an estimated index. Reversal negates both value and curve (`targets/builtin.py:690–708,932–939`). |
| Key, maps, limits, warnings | No finding. Checked §3 anchors. Existing keys distinguish known in sample from stacked learned on 40 bins. Three folds and the primary known resolution describe runs. Keep exact paired values, independent warning path, replaced condition and retained row. Resolved maps alone cannot authorize a fitted rule. |
| Actual comparison set and tests | F1. Reference resolution is right. Checking only pairs of active maps misses another unmeasured contrast. |
| Study classification | No finding. Unaffected under guide/studies.md. No change to any recorded statistic for shift-policies, point-shift-learned-density, mtp-density-tails or policy-point-mtp. The wrong-policy control reads value and SE. No red-cell repair, invalidation, new design, power calculation or rerun. |
| Scope, docs, tests and operations | No other finding. Checked §4 and §7 anchors and searched docs and tests for the row names and broad cap/learner claims. The declared-cap fixture change keeps the tuned negative. No new result, engine, method, key, estimand or option affects plots, assessment or sweeps. No open question. |
| Nuisance standard | No finding. QuadraticShiftOutcome, OracleShiftDensity, OracleShiftOutcome, linear regression, polynomial least squares and regularized HistGradientBoostingClassifier are study inputs. Default boosters describe a probe. The known-marked logistic regression is a test double. No new learner, class or setting gate, or certification. Keep the analyst's choice, responsibility and validation links as planned. |

## 1. Blocker — a second natural policy can still get an unmeasured Wald label

Plan lines 43–44, 92–94 and 101–105 allow identity means and reject active against active. Two differently named identities also produce a contrast. Names must be distinct (`interventions/policy.py:4536`), but the maps need not differ. Neither study measured natural minus natural. It has a zero curve and a degenerate interval, so reversal of a measured comparison cannot justify the label. The proposed pair and active-comparison tests both let it through.

Single fit at the library base, from its root with `.venv/Scripts/python.exe -B -` and this stdin

```python
from tests.studies import canonical_shift_policies as s
from cleverly.interventions import Scale
d=s.shift_dgp(curvature=s.PRIMARY_CURVATURE)
f,_=d.sample(1400,policies=s.POLICIES,seed=248899,backend="pandas")
g=s.OracleShiftDensity(d,tuple(s.bin_edges(f.A.to_numpy(),320)))
m=s.TMLE(policies=[s.Shift(0,None,name="A"),Scale(1,None,name="B"),s.Shift(.5,3,name="C")],cross_fit=False,density_bins=320,treatment_learner=g,outcome_learner=s.QuadraticShiftOutcome(),simultaneous=False,random_state=0)
r=s.fit_shift_estimator(m,f,d)["ate_policy[B vs A]"]
print(r.psi,r.std_error,r.support.label)
```

Output for estimate, SE and label was `0.0 0.0 supported`.

Require exactly one natural side and one measured active side per emitted difference on either row. Fold identity against identity into the same fit-wide condition, name the comparison, preserve the numeric output and document the rule. Test the witness on both rows and keep means alone eligible. Keep positive identity tests by substituting each identity for the original reference. Appending it as in `tests/unit/test_policy_map_label.py:158–166,253–258` can itself create this negative case. With the active map as explicit reference, both reversed contrasts should remain eligible.

## Remediation for rev 2

| Finding | Decision | Sections changed | Reason for rejection |
| --- | --- | --- | --- |
| B1 (F1) | Adopted | §§1–3 require one identity and one measured active policy per emitted difference on both rows. §4 covers both failure cases, reversals, means and identity substitutions. §7 documents the rule and limits. | — |
