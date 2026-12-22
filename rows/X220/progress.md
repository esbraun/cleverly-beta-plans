# X220

## Current state

- State: Plans #1989 landed rev 2. The calibration table and G14 regression are pushed. The baseline failed the visit-4 assertion after the populated band and visit-5 checks passed.
- Branches: Plans `audit/x220-implementation` @ 04b4183f67f1. Library `audit/x220` @ 0ee6e07562f.
- Open PRs: none for the library row.
- Running jobs: none.
- Open decisions: none.
- Next step: Finish all three estimate paths and verify the new regression tests against the fix.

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
