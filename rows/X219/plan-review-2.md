amend then implement

X219 Rev 2, plans main `070d1ce9703d`, library `d13835f3229`. Checked base locators at `e88577adc2a` and X217 changes on the implementation branch.

Blocker 0 · Major 1 · Minor 0 · Nit 0

| Claim | Verdict |
| --- | --- |
| Sources and acceptance | No finding. Checked the listed code, test, study, development and reference passages against the cited revisions. The fixed-subset counterexample addresses EFA-036. No new literature claim. |
| Theory | No finding. The arm residual has conditional mean zero given treatment and W, and the centered regression is orthogonal to treatment scores. A fixed correct subset gives the ordinary product remainder with no estimated-index swap. The interior RR and OR derivatives include both arm errors. Theory alone gives no finite-sample assurance. Failure of the restriction can leave a term linear in outcome error. |
| Registered evidence | No finding. Primary LDA runs in sample only. Both means have accuracy checks and descriptive interval summaries. Property scores read ATE only, even though both fitting modes request the means. The calibration and treatment-correct references exist. Neither ratio has direct evidence. |
| Direct requests | No finding. Family containment at _support.py:612 excludes either P2 name alone and all mixed P1/P2 fits once T54 is P1 only. ATT and ATC stay outside. Binary and splitting restrictions survive. X217 passes names at influence.py:1054 and _arm_leverage.py:332. The Wald filter at _support.py:3669 retains the stacked ATE and withholds study evidence on stacked means. |
| Derived requests | No finding. Removing P2 also removes automatic derived permission. Both results.py:898 and :1661 check it. A supported pair of in-sample means must still yield an experimental difference or ratio. Stacked contrasts retain the component reason once. Unmatched direct fits have no T54 kind to check. |
| Witnesses and studies | No finding. Separate single and joint requests, supported components, the missing-row mutation and mode controls distinguish the failure paths. Retain exact-law and invalid-restriction witnesses. No numerical estimator or verdict changes, so no rerun, power calculation, new comparator, or red-cell decision. |
| Plots and assessment | No finding. No class, method, engine, target, family, option or key added. Dispatch, validation, sensitivity, refutations, plots and sweeps stay unchanged. |
| Documentation | The preliminary README finding is resolved in §7. A search of docs and tests for T54 and the study slug confirms the page list. One substantive correction within that list remains below. |
| Nuisances | PerturbedLogistic is the study's declared logistic GLM for both slots with controlled perturbations or column omissions. No learner ships or enters a new gate. RandomForestClassifier below is only a diagnostic user-supplied learner. The fourth nuisance requirement needs explicit treatment. |
| Open questions | None. |

1. **Major — correct the flexible-learner support claim in §7.** The planned target and mode edits leave an independent false label in `docs/technical-reference/method-evidence/option-treatment-adjustment.md:173–175`. It says flexible learners read experimental. The stacked ATE below is supported with a random forest. The in-sample adaptive condition in `_support.py` does not apply to this iid stacked fit. The page also lacks the user validation guidance required by `guide/science.md`, “The nuisance standard”, point 4. Amend §7 to replace that blanket claim with the actual measurement limit (logistic GLMs only), distinguish any applicable in-sample theory condition, and say users choose and validate their learners with a link to `../../user-guide/methods-learners.md#choosing-and-checking-learners` and `result.assess()`. Follow the X217 example at `option-outcome-by-arm.md:167–169`. Keep the estimator and learner gates unchanged.

## Verification

From the library root with `.venv/Scripts/python.exe -`, these are the relevant checks and summarized outputs.

```python
import csv
from tests.studies import _option_adjustment_laws as l
from sklearn.ensemble import RandomForestClassifier
for name in ("performance-tests", "properties"):
    with open("tests/canonical/option_treatment_adjustment/" + name + ".csv") as h:
        rows = list(csv.DictReader(h))
        print(sorted({r.get("estimand") or r["property"] + "/" + r["cell"] for r in rows
                      if "estimand" in r or r["cell"].endswith("correctly_specified")
                      or r["cell"] == "treatment_correct"}))
f = l.draw("LDA", 2000, 712)
for s in ("lda_in_sample", "lda_stacked"):
    for names in (("rr",), ("or",), ("ate","rr"), ("ate","or"), ("ate","ey1","ey0"), ("att",)):
        print(s, names, [v.support.label for v in l.fit(f,s,estimands=names).estimates.values()])
    r = l.fit(f,s,estimands=("rr","or","ate"),random_state=712,n_jobs=1)
    print(s, [(k, round(v.psi,8), v.support.label) for k,v in r.estimates.items()])
r = l.fit(f,"lda_stacked",estimands=("ate",),random_state=712,n_jobs=1,
          outcome_learner=RandomForestClassifier(n_estimators=50,min_samples_leaf=10,random_state=712))
print(r["ate"].support.label, r["ate"].support.row)
```

Primary names were ate, ey0, ey1. Selected properties were double_robustness/treatment_correct and interval_calibration/{in_sample,stacked}__correctly_specified. Both modes supported every listed direct estimate except ATT. The joint fit supported RR and OR at 1.21798491 and 1.47367133 in sample and 1.21654625 and 1.46955517 stacked. The forest control returned supported T54.stacked. These are routing witnesses only.

## Remediation

| Finding | Disposition | Section changed | Basis |
| --- | --- | --- | --- |
| 1 (Major) | Adopted | §7 Documentation | The study measured logistic GLMs only. With the same random forest, the ATE interval was experimental in sample and supported stacked. Explain the in-sample Donsker condition and direct users to learner checks and `result.assess()`. |
