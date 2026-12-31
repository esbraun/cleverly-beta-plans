# X408 review, plan rev 4

**Verdict — not clear for the reserved run.** One blocker and one major affect the harness. One minor affects private transform metadata. I found no change to public inference caused by the merge.

## Blocker — the comparator can accept changed inference

**Reproduction — `mutations.py`.** In `comparator.py` lines 250–253, `gaps` checks display keys but compares their values only when the point and SE match exactly. A permitted rounding difference therefore disables the check on every display value.

On hazard part 0, index 0, I changed the build’s displayed total p-value from 0 to 0.75. The comparator rejected it. Moving the point one floating-point step (2.22 × 10⁻¹⁶) made the same mutation pass. In a separate copy, that step let both undefined any-event diagnostic limits become finite. A changed p-value also passed on non-full iterated-mean index 3.

This gap predates the patch and affects the new exception. In a controlled pair using a real zero-SE result, hazard tolerance allowed `"NaN"` versus a finite p-value after one step. Iterated-mean exactness at zero caught it.

Rev 4 requires the markers to agree across runs. Compare marker states unconditionally and check the other display values even when a point or SE moves within tolerance.

## Major — the worker can stop a correct result

**Reproduction — `infinite.py` and `infinite_parent.py main1`.** A constructed 100-row, one-visit panel compatible with part B produced the same valid cause difference on the table parent and build.

| Field | Result |
|---|---:|
| Point | 0 |
| SE | 0.049493 |
| Lower limit | −0.097005 |
| Upper limit | 0.097005 |
| p-value | 1 |
| Effective df | ∞ |

All variance and curve entries were finite. Equal squared contributions gave an infinite Satterthwaite reference.

`worker.py` correctly encodes this in `dfs`, then `snapshot` sends the public `effective_df` through `display` at line 165. Line 132 rejects infinity before the comparator sees the row.

This pre-existing check conflicts with rev 4. Encode the documented infinity consistently in both places and verify that the two records agree. I did not measure how often this occurs.

## Minor — a later transform loses a private reason

**Reproduction — `metadata_check.py`.** With two treatment decisions and X334-flagged inputs, supplying the transform directly retained `_inherited_flag` on the withheld sum. Calling `transform_estimate` afterward cleared it.

The latter calls `_input_reason` on an already withheld estimate, whose active `_flag` is empty. This falls short of the helper’s bit-for-bit promise. The leaves, support, public dictionary, summary and numerical results agreed. Neither route reopened inference.

## 1. Merge

`audit.ps1` confirmed that `041d4896` merges `d0b9d0d0` with `3992d44c`, the table fix on `145084bb`. The dense combined diff showed only the two import resolutions and the two assignments in `transform_estimate`. Seven documentation files differ from both parents but have no additional combined hunks.

`merge.py` checked both methods.

| Case | Observed behavior |
|---|---|
| Total after every follower failed | Withheld |
| Sum contrast, ratio-scale and log forms | Withheld |
| Total reconstructed from differences and control levels | Withheld |
| Simultaneous band containing the withheld total | Refused |
| Earlier total | Inference retained |
| Difference and ratio against a varying control | Inference retained |
| Copies and saved and reloaded fits | Decisions preserved |

The late stamp preserved the numerical fields, including curve bytes, plug-in SE and degrees of freedom.

In the two-decision fit, a source difference carried 0.00431316 of added variance. Its derived sum carried the X334 reason and `constant_node_plugin`. The sum had no addition of its own even with the screen off. `__post_init__` suppresses the visible flag on withholding.

I found no naturally fitted result with both a positive own `_added` and the withheld status.

## 2. Harness and controls

Against `7ca74e8a`, `124d4f06` adds 39 and 50 only to development iterated means, removes the development overlay and drops `colorama` and `pywin32-ctypes`. The reserved schedule is unchanged.

**Nine development triples passed with zero point and SE gaps.** Part 0 index 39 produced exact zero for the table total and restricted mean. Part 1 index 50 gave about 6.08 × 10⁻¹⁸ for the total here, so it exercised the positive-SE branch.

The new local check accepts `"NaN"` only at exact zero with both limits equal to the point. It still accepts a finite p-value at zero if all runs agree. Missing fields, displaced limits and a positive SE as small as the smallest positive float failed the relevant checks.

**Both new controls fail for the stated reasons.** The original estimate passed validation first.

| Control | Failure |
|---|---|
| Missing p-value beside positive SE | `AssertionError` at line 96 |
| Missing limit | `TypeError` from `math.isfinite` at line 94 |

The limit control supplies the string `"NaN"`. It tests a nonnumeric limit. I separately checked absent keys.

All 36 comparator controls rejected their mutations. The worker and closed-form controls also passed.

### Reserved seed

`audit.ps1` checked all 165 tracked X408 files, including 34 output logs. The reserved values appeared only in explanatory text and guarded schedule definitions.

**I found no evidence of a reserved draw.** I never drew it or started final mode.

## Verification limits

`review.ps1 -Tests` reproduced the findings and **89 targeted tests passed**.

`parent.ps1` and `actual.py` generated the triples using hash-verified source files from the table parent for the three changed modules, with the new incidence module excluded. There was no separate base checkout, so I tested the worker functions and comparator directly.

I did not verify a full supervisor run, Linux installation, the full suite, absent study artifacts or unrecorded executions.

Both checkouts and the harness were left unchanged.
