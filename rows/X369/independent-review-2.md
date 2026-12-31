# X369: second independent review of the change

Scripts and outputs: [independent-review-2](independent-review-2/). The report calls that folder `scratch`.

**Revise `b620886c90c3bceff6979762ab8851549c23da8a` · Keep the hold.** All eight original findings are closed. The horizon repair introduced one major regression.

## Original findings

- **B1 · Closed.** Both estimators refuse a supplied five-fold split under replicate refitting. The longitudinal refusal precedes the first policy call.
- **B2 · Closed.** The revised control passed outside pytest with 20 sampling units. One in-sample split returned one draw, and the linearized five-fold fit called the step five times.
- **B3 · Closed.** Both comparisons rejected the failed-deletion mutation. The unchanged fit had zero failures and 45 of 45 finite entries.
- **B4 · Closed.** Multiplying the production covariance by four failed all nine entries. The first was 0.1844371 against an independent 0.0461093.
- **B5 · Closed.** The revised claims allow equal variances and independent fold errors. The examples returned 0.44444444 twice and four counts of 4. The inverse bound and both remainder rates are explicit.
- **M1 · Closed for the reported case.** Without pooling, both engines gave warning counts `[0, 1, 0, 0]` for the two risks, early ratio and restricted mean.
- **m1 · Closed.** Replaying in either direction added the warning on restored intervals and removed it on withheld ones. Records without the sentence stayed equal, including the width information checked.
- **m2 · Closed.** The guide identifies clustered categorical LTMLE and links the remaining conditions. The mixed visit warned under the default and refused the jackknife.

## New major · Pooling can make an early risk read a later fitted policy

In `src/cleverly/longitudinal/estimator.py`, `_project_fits` (line 5083) can average risks across visits. `policy_tie_labels` (lines 5644–5650) checks only each contributor’s original horizon. With `isotonic=True`, the first risk below combines 0.574896 and 0.504156. Changing only the second-visit policy moves the first risk from 0.539526 to 0.574896. Its interval, difference, copy inside the difference and restricted mean all lack the warning in the pooled case. The stored draw and fitted-bound replay reproduce the omission.

`pooled.py` prints the second arm, number of moved levels, estimates and warning counts. The order is first risk, second risk, first difference, copied first risk and restricted mean.

```python
from tests.unit.test_cluster_jackknife_fitted import *
from sklearn.dummy import DummyRegressor

warnings.simplefilter("ignore")
rng = np.random.default_rng(369)
f = fitted_frame(400).copy()
f["A1"] = rng.binomial(1, .5 + .38*np.sign(f.W))
f["E1"] = rng.binomial(1, .5 - .4*np.sign(f.W))
f["E2"] = np.maximum(f.E1, rng.binomial(1, .1 + .45*(f.V1 == 1)))
f["A2"] = f.V1.where(f.E1 == 0)
for arm in (0, 1):
    plans = scripted_regimens({"p": (0, (arm,)*5), "a": (1, 1)})
    r = LTMLE(plans, n_folds=5, random_state=0, isotonic=True,
        g_bounds=(1e-6, 1.), reference="a", restricted_horizons=[2],
        simultaneous=False, outcome_learner=LogisticRegression(),
        pseudo_learner=DummyRegressor(), treatment_learner=LogisticRegression()
    ).fit(f, **(FITTED_COLUMNS | {"outcome": ["E1", "E2"]}))
    p = "p, fold average"
    x, y = [r[f"risk_regimen[{p} @ t={i}]"] for i in (1, 2)]
    c = r[f"ate_regimen[{p} vs a @ t=1]"]
    items = [x, y, c, c.components[0], r.rmst(p, 2)]
    assert all(z.supplies_inference for z in items)
    print(arm, len(r.isotonic_moves), [round(float(z.psi), 6) for z in items],
          [z.support.reason.count(POLICY_TIE) for z in items])
```

```text
0 2 [0.539526, 0.539526, 0.120213, 0.539526, 1.460474] [0, 1, 0, 0, 0]
1 0 [0.574896, 0.767402, 0.155583, 0.574896, 1.425104] [0, 1, 0, 0, 0]
```

At `75722fa02` the numbers matched and both rows had five warnings. The pooled row needs all five. The unpooled row is now correct. Track the horizons pooled into each level in both the fit and replay, propagate them to derived estimates, and qualify the early-risk exception in `docs/technical-reference/inference.md`.

## Checks and limits

Ordinary fits, eligible repeats, supplied-split replays and random-common-cause refuters ran on both estimators. Competing risks, repeated outcomes and a held decision gave the expected warnings in the cases checked. A fitted policy with `msm=` was refused before estimation. All six jackknife routes matched independent covariance calculations.

I reran the first review’s scripts. `broad.py` reproduced its recorded errors on `.interval` and a grid containing `None`. `compare.py` exercised the corresponding fits and valid replay. Git listed 12 files in the specified repair diff. I ran no suite or study and could not verify coverage from the absent raw draws.
