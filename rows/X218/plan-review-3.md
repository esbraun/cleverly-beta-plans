implement

X218 Rev 3 at plans 0e31528e3e2dabc9459d9e6ffa8e247337bc841c. Library b933d94135bab99bbb86034f3189f61a577ed0e8. Zero blockers, zero majors, zero minors, zero nits.

Repeat limited to Rev 2 finding 1, its remediation table and the plan diff since 032ae0779656.

| Verified claim | Verdict |
| --- | --- |
| §§1, 3, 7. The cached reference governs replay. | No finding. estimators/tmle.py:7435–7441,8659,10094–10115 passes the cached arm code and labels to targeting. interventions/policy.py:4436–4442 stores ordered names and the code. Checking all draws before the early return covers ordinary fit, replay and reconstruction at estimators/tmle.py:4696,8561 and estimators/base.py:1946. The documentation change describes that distinction. |
| §3. Recompute the comparison veto and eligibility together. | No finding. estimators/tmle.py:8500–8514,8534–8561 supplies the current request. _support.py:4616–4630,4705–4762 permits replacing just the policy condition. Both active maps qualify individually under _support_rows.py:3340. With a cached active reference their mutual difference fails, but means alone introduce no comparison. With cached natural the measured pair alone qualifies at 20. targets/base.py:87,663–676 and inference/influence.py:1047–1055, inference/results.py:2026 provide the naming and stamping paths. |
| §4. The controls distinguish substitution from reversal. | No finding. targets/builtin.py:689–707,939 subtracts the reference mean and curve for each non-reference arm. Genuine two-arm reversal negates both and preserves two-sided coverage. The receiver-only control below exposes the false pass even with saved conditions. The converse replay checks false rejection. |

## Findings

None. Rev 2 finding 1 is addressed in the plan. The library still exhibits the pre-implementation failure.

## Probe

Run the Rev 2 three-arm reproduction through the assignment to r with .venv/Scripts/python.exe - and replace the remaining lines with

```python
for req in [('ate_policy',), ('ey_policy',), ('ey_policy','ate_policy')]:
    for cond in [(), r.config.support_conditions]:
        v,_=est("n").retarget(r.data,r.nuisance,estimands=req,conditions=cond)
        print(req,bool(cond),list(v),{e.support.label for e in v.values()})
```

Output summarized across both condition settings. Every label was supported. Differences returned n vs a and b vs a. Means returned n, a and b. The combined request returned both sets. Rev 3 correctly requires experimental labels for every output whenever the unmeasured b vs a is present.
