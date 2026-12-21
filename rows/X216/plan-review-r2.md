implement

X216 rev 2 at plans e475f5032913, library e016075d85e. Blocker 0, major 0, minor 0, nit 0.

Repeat review limited to B1 and the changes in `git diff 22ef2de28fe0 e475f5032913 -- rows/X216/plan.md`. Source inspection only.

| Verified claim | Verdict |
| --- | --- |
| ??1, 3 and 7 distinguish measured means from emitted differences on both density rows. | No finding. The declarations in `tests/studies/canonical_shift_policies.py:37?48` and `tests/studies/_point_shift_learned_density_law.py:69?90` pair each active shift with natural course. The revised limits and message preserve separate grids and the fit-wide consequence required by scope.md. |
| ?3 checks every emitted pair and skips comparison checks for means alone. | No finding. `estimators/tmle.py:8126?8139` resolves the first or named reference. `targets/base.py:663?665` and `targets/builtin.py:690?708,924?939` emit each other policy against it. The plan carries that decision through both classification paths in `_support.py:4779?4793,4597?4628`. |
| ?2 covers reversal and duplicate identities. | No finding. Swapping the operands negates both subtractions in `targets/builtin.py:699?706`, preserving the pointwise Wald SE and reflecting the endpoints. Distinct names can encode identical maps (`interventions/policy.py:1425?1448,4531?4537`). Their difference and curve vanish. The rule excludes this comparison even when each mean qualifies. |
| ?4 detects both an omitted comparison and an overbroad restriction. | No finding. The default reference exposes B vs A between identities. An active reference makes both reversals eligible. Replacing B with a measured shift moves the failure to B vs C despite eligible A vs C, catching a first-comparison-only check. Means alone remain eligible in both configurations. Substitution preserves positive unit Scale and identity-piece coverage (`_support.py:4445?4456`, `tests/unit/test_policy_map_label.py:110?115,158?166,253?258`). |

## Findings

None. B1 is resolved in the plan.
