# X220

## Current state

- State: Reproduced EFA-037 at library 67e12827d41. The plan goes to independent review on plans main. Library #1249 owns the main repair for #1250.
- Branches: plans `audit/x220-plan` based on `audit/x220` @ 4175e45f02ef (merged in #1987). Library `audit/x220` starts at 67e12827d41.
- Open PRs: none for the library row.
- Running jobs: none.
- Open decisions: none.
- Next step: Review the plan against the registered contrast, including stored and replayed estimates.

## Reproduction on 2026-12-22

Run in the library environment at 67e12827d41.

```python
from tests.studies import point_survival_properties as s

r = s.fit_label("survival_t5", s.draw("survival_t5", 2000, 191214), simultaneous=True)
for h, v in [(5, "arm0"), (4, "arm0"), (5, None)]:
    e = r.rmst("arm1", h, versus=v)
    print(e.psi, e.ci, e.support.label, e.support.row)
    node, spacings = r._restriction(h, "RMST")
    print(r._restricted_weights(("arm1", v, None, node, "rmst"), spacings))
```

The visit-5 difference (0.26118778067042325) and visit-4 difference (0.15170574834465894) both
reported supported under G14.survival. The visit-5 single arm (4.037766836693386) was experimental.
Only the first contrast matches tests/studies/point_survival_properties.py:125–134. It subtracts
arm1 risks from arm0 risks at visits 1 through 4. The second stops at visit 3. The single arm
subtracts arm1 risks at visits 1 through 4 from 5. The estimates matched these sums within
1.2e-16. The defect concerns the evidence label. This probe used one fit and no study rerun.
