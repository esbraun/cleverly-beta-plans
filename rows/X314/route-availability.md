# X314 availability of the nine DR fits
Rev 2, 2026-12-24

Gated diagnostic under [plan section 3](plan.md#required-coupled-updates-on-shared-paths)
and [frozen acceptance](frozen-acceptance.md). This is the **separate output
check** after the focused outside repeat. No launch under hold. Require a
clean design and implementation review, a pinned candidate with no unresolved
probe loss, a reviewed mechanical brief and effective clearance first.
This check cannot license a claim, renew evidence or establish calibration.

## Compare like with like

Use the nine calls in `4aa4040b12ba:rows/X314/route_probe.py`. For each
kind take every integer index 0 through 39. Keep inputs and row order,
nuisances, folds, truth, configuration and requested outputs fixed. The
four registered study modules and the arm-indexed laws agree between
the three source trees. Use the locked Python 3.13 environment, one
thread per worker (all five native limits and CLEVERLY_THREAD_LIMIT at 1), fresh processes and verified separate imports per role.

| Role | Library commit | Purpose |
| --- | --- | --- |
| R | e8935ffeb594e797dd2a3c1a1ab9a61d0c29073e | Review reference |
| D | eccc61e254dce3543b2926218b3b6694e913a477 | Frozen shipping reference |
| C | 26a892ca2a3b0dbeae753083b1e5956a1c09a555 | Both stopping repairs |

| Kind | n | Requested fit |
| --- | ---: | --- |
| mar | 2,000 | Randomized binary MAR, both means and difference |
| multimar | 2,000 | Randomized three-arm MAR, three means and two contrasts each for difference, risk ratio and odds ratio |
| comp:binary_observational_mar | 2,000 | Observational MAR, means, difference and both ratios |
| comp:binary_mar_outcome_and_treatment | 2,000 | Outcome and treatment missing, same five DR targets |
| canon:outcome_correct, canon:treatment_correct, canon:both_correct | 3,000 | Each regime separately, both means and difference |
| ord_g_only, ord_Q_only | 2,000 | Each single guard separately, difference and treated mean |

Use each registered module's own draw, declared sample size and full
fit at the specified scenario. The ordinary calls use draw 970000+i
and learner split 980000+i, distinct from M2000. Preserve the simultaneous
request for the multi-arm and both composite calls. Both ordinary calls
use the default `simultaneous=None`. Preserve their automatically supplied
bands when eligible and record the reason for any absence. Never force the
option or drop a band from the comparison. Judge returned bands by their
actual family, endpoints and member, independently of pointwise eligibility.
A withheld pointwise interval may coexist with a valid identity band.
Record membership and the omission reason for each absent member.
Unexplained absence blocks passage. The independent
empty-guard comparator in the composite registration is a separate fit.
It cannot replace a dependent output. Its check and every other affected
setting beyond these nine remain in [the evidence audit](targeting-evidence.md).

## What can fail

Use the same first two keys per kind per role for a separate smoke of
54 fits. Verify setup, pairing, all expected targets and families, reports
and checkpoint ingestion before the full 1,080 fits. A shape defect common
to all roles still fails. Require a recorded smoke review and an explicit
full assignment after resolving all warnings, omissions, refusals and
baseline discrepancies. A complete report is only a successful key join. Keep smoke separate and count its overlapping
keys once in the decision. Investigate inconsistent repeats. Never choose
a seed, threshold or fit on the smoke. Stop on a smoke defect or a real
loss. Retain every failed attempt. Keep sanitized failure markers in
every snapshot and stderr separately in private storage. Either failure
channel requires diagnosis before retry, including failure to publish
a marker. Never treat these attempts as unstarted jobs. No alternate keys or subset verdict.

Require 40 complete unique triples per kind. Keep each key and all
warnings, refusals and exits, including changes between R and D. Resolve
any baseline discrepancy before passing. Count losses from each baseline
to C separately for fit return and each requested point, SE, interval
and dependent simultaneous output. Count each kind's union by key as
well. Require zero new losses in every comparison. Missing or mismatched
inputs or an unverified expected refusal block passage. A recovered fit
cannot offset a newly lost one. Tabulate convergence, qualification and
support transitions separately. Investigate every change and unexplained
discrepancy. Preserve unsafe withholding and the [movement
rules](movement-limit.md). Do not classify availability as clear support.
Apply all rules conjunctively and stop here for diagnosis on a miss.

The 40 keys per kind match the outside review's panel. On the old
candidate those four missing panels lost 39, 40, 18 and 8 fits respectively.
The 40 g-only draws also include one known outcome refusal. They provide
direct controls for the two repairs. Canonical fits control for a regression
on explicit bounds. The Q-only arm exercises the treatment route without
the joint outcome correction. M1000 key 15 and M2000 key 165 remain required
by the separate outside repeat. Do not substitute one type of witness for
another. With independent draws at a 5% loss rate the probability of
detecting at least one in a panel is 1 minus .95 to the power 40, about
.871. At 1% it is only .331. Zero losses would still allow a two-sided
99% exact upper limit near .124. There is no population no-loss claim.
The separate 800-key gates and eventual registered evidence remain binding.

## Controls before dispatch

Use synthetic records to check that the reader rejects a missing or
duplicate key, mismatched identity or fold, swapped role, missing
contrast, new failure, missing interval, nonfinite SE and lost band.
Include a simultaneous loss on one key and recovery on another, an
unchanged valid triple, an unresolved baseline change and a fit that
returns with a warning. Exercise resume rejection after changed settings
or invalid checkpoint content. These reader checks involve no additional
estimator fixtures. Review them before dispatch. Checkpoint and preserve
all raw records separately from derived reports. A runner has no authority
to reinterpret results.


## Review trail

The [design](route-design-review.md), [capture](route-capture-review.md)
and [driver](route-driver-review.md) reviews read 26a7a10e5e63. The same
tree is 30133c8e95e5 after correcting the X314 commit title. The changes
above preserve the original panels and margins. Require repeat review
before dispatch.
