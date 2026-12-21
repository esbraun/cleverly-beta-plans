implement

X199 rev 2 | plans main 37f5e6e36c0e | library fbfcb13694e
Blocker 0 | major 0 | minor 0 | nit 0

Repeat review of the remediation table in plan-review.md and the plan changes since 0b96425aaccd.

| Claim checked | Verdict |
| --- | --- |
| Finding 1, membership and rank | Resolved. structural.py 2818–2823, 2915–2923, 2955–2987 and 3363–3392 establish the relevant inputs and consumers. Marking takes before squaring protects both the contrast stack and level attribution, including on training subsets. For attribution use presence of another taken level in the same pattern. Positive membership here refers to the prepared weights (data/validate.py 607–632). |
| Finding 1, information and tests | Resolved. Each affected pattern and level has its own positive maximum. Dividing by it leaves the Kish ratio invariant and gives a unit term in the denominator even when the other arm has ordinary weights. For equal weights the ratio is the group size, so the balanced binary formula in structural.py 3032–3068 gives half that size. The single-arm cases catch scaling by the whole pattern. Zeroing that arm removes a contrast direction. The unequal-weight control distinguishes effective counts from row counts. The rule preserves ordinary accumulation and separates exact floor decisions from study helper output (197–210, 3426–3441). |
| Finding 2, attribution | Resolved. The historical progress entry at fce5132025f3 matches the local slopes, SEs, refusals and warning statements at the reported precision. recoding.py and recoding.txt verify the external count ordering and shifted node diagnostics separately. |
| Other affected algebra and controls | No finding. The plan distinguishes the effective-count proxy from a fitted weighted Jacobian and checks conditioning on the contrast stack as well as the design. The added determined patterns keep the incorrect product nonconstant on the full sample while it vanishes on the varying patterns. |
| Study impact | No finding. structural_nested_mean_properties.py 275–278 passes the law features through. blip_projection_laws.py 123 specifies the additional feature declaration. snmm_cell_floor.py 389–417 compares exact half-open endpoints. The amended audit covers tuning and discarded draws, ties, helper values and changed fold decisions. Neutrality remains to be established before sign-off. The rerun gate follows testing-strategy.md 235–271. No studies run. |

## Findings

None.
