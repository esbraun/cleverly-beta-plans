amend then implement

X218 Rev 2 at plans 032ae077965614a620301042ee9eb328e5ef28d8 (revision 4d004bc4b8a4). Library b933d94135bab99bbb86034f3189f61a577ed0e8. One blocker, zero majors, zero minors, zero nits.

Repeat scope limited to the remediation table and changes since fb681914f58a.

| Claim | Verdict |
| --- | --- |
| 1. Fixed-map provenance at 20 and 320 | The every-draw record and substitution witnesses address the prior map hole. At b933d94135b estimators/_nuisance.py:3293–3308 and interventions/policy.py:4436–4451 provide the attachment point. _support.py:4616–4630,4721–4762 require the proposed ordering. The reference control and comparison check need finding 1. |
| 2. Learned controls | No finding. X216 8c56abdf06c _support_rows.py:3329–3333,3383–3390 and tests/studies/_point_shift_learned_density_law.py:71,86,111 distinguish cap 3 from cap 5. The latter isolates stacked 40 from grid misses. |
| 3. Grid fixture | No finding. X216 tests/unit/test_policy_map_label.py:373–415 and learners/density.py:510–552 agree with the seeded probe below. Comparing oracle edges and requiring actual refinement at 20 distinguishes final and core counts. |
| 4. Anchors | No finding. X216 _support.py:3579 builds nearest-row text. At e88577adc2a tests/studies/shift_policy_properties.py:331–345 covers the control through concatenation. The added nuisance and rate qualification confines the property claim to the studied assumptions. |

## Findings

1. **Blocker. A receiving reference change leaves the cached comparison intact.** Rev 2 §§3–4 requires a negated contrast on replay. At b933d94135b estimators/tmle.py:8659,7435–7441 uses nuisance.policies.reference, while _support.py:4721–4762 can retain the receiver's check. All fixed records can agree and the receiver can still make an unmeasured active-versus-active contrast look supported at 320. The probe reproduces both failures. Specify that the effective reference for replay is the actual cached code read by targeting, validated against the ordered names across draws. Recompute the entire comparison veto and eligible names from that reference after condition replacement. Keep the fixed provenance independent of reference. Test receiver-only changes for unchanged contrasts, including the three-arm failure below with and without prior conditions. Test negation with a separately fitted reversed reference or an explicitly changed valid PolicySet.reference on the replay fixture. Preserve numerical behavior.

## Reproduction

Run each variant with .venv/Scripts/python.exe - from the library checkout.

```python
import numpy as np
from tests.studies import canonical_shift_policies as k
from cleverly.interventions import Shift
d=k.shift_dgp(curvature=k.PRIMARY_CURVATURE)
f,_=d.sample(1400,policies=k.POLICIES,seed=248899,backend="pandas")
print([len(k.bin_edges(np.asarray(f.A), b))-1 for b in (3,20,320)])
def est(ref):
    return k.TMLE(policies=[Shift(0,cap=None,name="n"),Shift(.5,cap=3.,name="a")],
        reference=ref,outcome_learner=k.QuadraticShiftOutcome(),
        treatment_learner=k.OracleShiftDensity(d,tuple(k.bin_edges(np.asarray(f.A),20))),
        density_bins=20,cross_fit=False,simultaneous=False)
r=est("n").fit(f,outcome="Y",treatment="A",covariates=list(d.covariate_names),treatment_kind="continuous").single()
v,_=est("a").retarget(r.data,r.nuisance,estimands=r.config.estimands,conditions=r.config.support_conditions)
for estimates in (r.estimates,v):
    print([(name,e.psi) for name,e in estimates.items() if name.startswith("ate_policy")])
```

Output

```
[7, 31, 320]
[('ate_policy[a vs n]', 0.31145033364066327)]
[('ate_policy[a vs n]', 0.31145033364066327)]
```

Second command uses the same imports and sample, replacing the code from def est onward.

```python
def est(ref):
    return k.TMLE(policies=[Shift(0,cap=None,name="n"),Shift(.5,cap=3.,name="a"),Shift(.25,cap=None,name="b")],
        reference=ref,outcome_learner=k.QuadraticShiftOutcome(),
        treatment_learner=k.OracleShiftDensity(d,tuple(k.bin_edges(np.asarray(f.A),320))),
        density_bins=320,cross_fit=False,simultaneous=False)
r=est("a").fit(f,outcome="Y",treatment="A",covariates=list(d.covariate_names),treatment_kind="continuous").single()
v,_=est("n").retarget(r.data,r.nuisance,estimands=r.config.estimands,conditions=r.config.support_conditions)
for estimates in (r.estimates,v):
    print([(name,e.support.label) for name,e in estimates.items() if name.startswith("ate_policy")])
```

Output excluding the uncapped extrapolation warning

```
[('ate_policy[n vs a]', 'experimental'), ('ate_policy[b vs a]', 'experimental')]
[('ate_policy[n vs a]', 'supported'), ('ate_policy[b vs a]', 'supported')]
```

## Rev 3 remediation

| Finding | Decision | Plan sections changed | Reason for rejection |
| --- | --- | --- | --- |
| 1 | Adopted | §§1, 3–4, 7. Rebuild comparisons and eligible names from the validated cached reference and actual target request. Separate receiver changes from genuine reversal and test the three-arm veto. | — |
