# X314 response to independent review 5

Plan rev 13, library `770aa786cdda`, 2026-12-27. **Hold retained.**
The counts for the full original panels below come from [review 5](independent-plan-review-5.md).
I used its two probe modules locally, selecting subsets of their own keys
and calling their jobs with one BLAS thread per worker. I instrumented
the original displacement and outcome calls before changing them.
The comparison tree is e8935ffeb594, using its src and studies and the
checkout's missing test utilities. These diagnostics do not establish
coverage, support, joint availability or permission for any launch.

## 1. Blocker. Composite missing-data displacement

The original 40 per setting lost 33 mechanism_drift and all 40 each of
both_wrong and both_wrong_low. Of 113 first vetoes 112 were high and
one low. Today and the review's ratio-only bypass lost none, with points
within .0003 SE. Locally the first five of each lost 3, 5 and 5 before
the change. All 13 first vetoes were high. In mechanism_drift at key 1
the first outer (9) moved expected mass from 29.952 to 123.2714
(R = 4.11563). The three first ratios ranged from 4.116 to 4.602,
the ordinary control from 3.117 to 4.357 and the low control from
3.102 to 3.749.

The check was intended to detect destruction of sparse inverse weights.
It assumes entry is a reliable reference. For W = 2, arm high, the
three-arm tables give truth .60 × .95 × .60 = .342 and the drift
.20 × .60 × .60 = .072. Even a perfect correction needs R = 4.75.
This calculation uses discrete_law_multi.G, PI_TREATMENT_THREE,
PI_THREE, WRONG_G_THREE and WRONG_RECORDED. Even direction alone
cannot certify a correction. In particular the negative controls
remain wrong. Their return is needed to measure that failure.

Record both tails on every missing-data comparison, including the separate
randomized factors, within-arm groups and product. Keep nonfinite
statistics fatal. Keep actual probability and inverse validation, bounded
root and correction certificates, clipped logit overshoot, gain and
transaction checks. No treatment odds rule changed. The gain check
detects a descending clipped root and the overshoot check detects a
large hidden extrapolation. Neither failed on the returned sample.
Their unit-test refusals still require separate diagnosis under finding 4.

Afterwards 40/40 positive fits and 40/40 in each control returned.
The first five per setting paired against today lost no fit and differed
by at most 6.47e−9 reference SE in point estimates. Exact-law E3 passes
with the original nonzero correction and 1e−12 point checks. Updated
test_missing_path asserts the former refusal flags and actual ratios,
retaining hard invalid-product and invalid-probability tests.

## 2. Blocker. Projection outcomes and free proposals

The registered losses were 8 glm 4k, 7 slow 64k, 3 slow 4k and 1 known
4k, zero both 4k and slow 16k. All 19 were (10). Today returned them
but consumed unconverged steps on 17. In the first 12 glm keys here,
key 1 failed on outer round 10. Its last three relative scores were
1.400e−6, 1.076e−6 and 8.270e−7 against 1e−10, with minimum prediction
.0005. The free Newton solve uses a slope for observations that clipping
then pins. Repeated small changes of offset can exhaust the 20 steps.

A partial solve can change reductions and disappear from the final
score. Keep the transaction refusal. On the final successful inner
Newton return only, if the actual score still misses, refine at the
same offset within the remaining 50-update inner budget. Pinned rows
retain their residual but have zero local derivative. Recompute on
each trial, require strict gradient improvement, the original inner
tolerance and no loss of fitting likelihood from solve entry. Reject
singular or unsuccessful refinements. Apply the chosen step to arms
and carries together. The original post-shrinkage score still decides.
The new fixed-design test has a pinned contribution −.025, so the
two free predictions must each be .4875. It also rejects a root that
lowers likelihood starting from .5.

Review 5 also found 10 outcome and 4 treatment failures on law P.
On the local 600-row subset the declared key 4 and estimated keys
2, 3, 9 and 18 failed outcome targeting. Estimated keys 1, 6 and 30
failed the raw probability check with maximum increments 31.029,
28.564 and 24.901. On this build key 33 reached 43.630 and rounded
to 1. At update 50 the largest absolute gradient was 2.60e−14
(limit 6e−8), but the exact strict margin was −1.11e−15.

The exclusion protects working logits and inverses. No raw proposal
is inverted. Require finite logits, price rounded saturation from
logits and retain the gradient, correction, strict separation, gain
and assembled score checks before projection. Apply the exclusion
at entry and to realized probabilities including complements and
carries. Preserve the frozen odds box and segment optimizer. At
saturation only, after Newton exhausts with small correction, check
nearby radial roundings in the same rank basis before declaring
failure. At key 33 a relative increase of 2^−46 gave correction
5.61e−16 and **positive** exact margin 3.70e−16. This changes the
candidate tested, never the sign criterion. The saturation test
distinguishes opposite signs even when both probabilities round to 1.

Afterwards all 240 projection fits returned. I verified unique keys
0 through 39 per group and finite estimates and SE fields on every
probe row, including the study's plug-in fields on withheld routes.
This includes the 19 keys that today returned and review 5 lost.
The probe cannot certify interval eligibility or statistical accuracy.
The final targeted law P check returned 158/160, up from 146/160 in review 5.
At 600 rows eight of the nine local failures returned, including
all four treatment cases. At n = 2,000 declared keys 11, 12, 24 and 36
needed refinement and returned. Key 36 needed it twice. Across those
five calls the maximum absolute gradient before refinement ranged
from 2.88e−9 to 1.10e−4 and afterwards was at most 6.89e−10, below
2e−9. The other estimated-mechanism refusal is below.

**Still blocked.** On law P with 600 rows and estimated treatment, key 3, a later clipped correction
reduced the maximum gradient from 3.014e−6 to 3.922e−13 against
6e−10, but fitting log likelihood fell from −389.137507 to −389.138447.
At n = 2,000 estimated key 24 similarly moved from gradient 3.062e−7
to 4.929e−14 against 8.607e−10 while lowering fitting log likelihood
from −1334.572655 to −1334.572866. A clipped score root need not
maximize the clipped likelihood.
Keep both refusals. Options for independent review are to derive a
different outcome path with a verified ascent and final equation
check, or separate the shared outcome changes and defer their release
while preserving the complete treatment repair. Returning arbitrary
unfinished steps or increasing the cap alone does not address descent.

## 3. Major. Movement-limit decision

The zero-only rule excluded four interior maxima (1000 keys 33 and
189, 2000 keys 59 and 103) and three full free caps (1000 key 143,
2000 keys 70 and 98). The four fractions were 6e−10 to 4e−4 with
2–22 rows projected. A strict interior optimum is evidence of
shortening even when its fraction is appreciable. A full free cap
provides no such evidence. It still needs a verified final state and
the same imbalance tests. The count of unrelated reference misses
does not bound numerical imbalance.

Under [rev 2](movement-limit.md) the review's 138 zero cases plus
four interior cases give 142 candidate held fits, with three separate
free caps. All 145 remain nonconverged. The review's conservative
upper bounds .028 ATE and .042 EY1 are below .10 SE before cancellation
and hence also bound the signed magnitude. At least 128 and 125 pairs
respectively were jointly solved out of 200 by the marginal counts.
These are classifications from the review, conditional on verifying
all block and target records, not a new panel reading. No ordinary
panel or frozen comparison was run. Keep both budgets, majority joint
convergence, eligibility, warnings and all availability and interval
gates. The decision fixtures check both zero reasons, interior and
free caps, contact, rounding, mixed blocks and unavailable or oversized
shares. The independent reader still needs to verify and supply inputs.

## Checks and remaining work

Targeted library tests covered missing paths and bounded steps, free
steps, segment likelihood and bounds, coupled transactions, the two
law P extreme proposals and composite E3. The 107-test and subsequent
47-test selections passed with overlap, as did the three final movement
fixtures. A separate temporary parametrization of law P over the
two sizes, both mechanisms and seeds 0 through 39 gave the two
refusals above. No existing convergence or support assertion was
removed. Ruff passed on changed Python files.


The review reported 360 paired route fits and 1,400 outputs with
no loss. Locally indices 0 and 1 on all nine routes retained all
18 fits and 70 outputs with every previously finite point, SE and CI
endpoint. All 18 pairs converged. Four reference cap exits changed to
tolerance. Repeat the full paired checks on the pinned candidate,
including each affected registration, before any clearance. Finding 4
and X141 trace synchronization remain open. No study or registration.
