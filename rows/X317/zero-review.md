# X317 correction reviews and handoff

The main CI run for #1309 passed at 08edf92f4e7b. An independent review on plans main then found a false negative on every zero plan. The earlier plan treated the public name as a new statistic. We adopt the correction because every blip loading is zero, including its variance contribution, on every fit. The existing gated checks of the identical reference mean count. This supersedes the zero-level assumption and examples in the earlier reviews and #1309 body.

| Finding | Resolution |
| --- | --- |
| independent-review.md 1 | Adopted in plan sections 1–4 and 7. Claude's #1311 maps the reference checks to all seven zero levels. |
| independent-review.md 2 | Keep the second check as a safeguard after aggregation. No separate evidence claimed. |
| independent-review-2.md 1 | Adopted. 75181ce8de0 added scattered and concentrated grouped fits. 7ed96540e9b extends the exact checks to both existing clustered tests. |
| Repeat review, finite df and withheld error | Adopted in section 4 and checked explicitly below. A withheld public standard error raises. |

Independent Codex review at 388c1fc5897 confirmed the primary and calibration mapping, no width-only evidence and no weakened shared tests. It found the same minor clustered witness gap. Fresh review of 75181ce8de0 and plan revision 2 confirmed the mapping and limits on Student t evidence. The new check for a non-null df did not independently prove finiteness, and the plan needed to distinguish withheld errors.

A fresh reviewer checked 75181ce8de0..7ed96540e9b and ran the following focused assertions directly on the PR head. The package-relative import worked. The scattered case gave finite df 18.284097893953223 and standard error 0.3940290845662427 on both estimates. The concentrated case withheld inference on both, with no df and equal diagnostic error 0.10893883755819597. Both public errors raised CapabilityError. The follow-up removes the two cross-fitted width entries since its binary fixture no longer needs a support column. A genuine unmeasured difference supplies the mixed witness.

```python
import math, pytest
from tests.unit import test_structural_deciding_clusters as t

original = t._assert_zero_plan_is_the_reference
seen = []

def check(r, plan):
    original(r, plan)
    a, b = r[t.NEVER], r["ey_reference"]
    assert a.plugin_std_error == b.plugin_std_error
    for e in (a, b):
        if scattered:
            assert math.isfinite(e.reference_df)
        else:
            assert not e.supplies_inference
            with pytest.raises(t.CapabilityError):
                _ = e.std_error
    seen.append(scattered)

t._assert_zero_plan_is_the_reference = check
for scattered in [True, False]:
    t.test_the_all_zero_mean_is_the_reference_mean_when_few_clusters_decide_it(scattered)
assert seen == [True, False]
```

Final fresh plan repeat passed at 9b9a1fc4292f. Finite df and withheld diagnostic and refusal assertions are recorded one-time checks. The library tests check the non-null df and the matching statuses and supplied errors.
