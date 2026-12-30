# X357 checks on fcae02df915bfdb07c1e94d8c87d6d709453331f

## 1. Reproduction

Run repro.py rare 100000 400 and repro.py confirm 3570000 3200, then read.py rare confirm.
Use one numerical thread, with tmle/src and tmle on the import path. Each batch resumes by seed.
The two original start seeds are unspecified in X353/probes/results.md §1. This is a fresh reproduction.
After an initial pass that skipped whole draws on unavailable intervals, rerun the same command
to fill those seeds with missing endpoints only at withheld horizons. Blank endpoints never enter coverage.
The CPU clock is cumulative within each process. Each file has three estimates per successful fit.

X353/probes/sup.py's stay law draws 2,000 independent rows. Start treated with probability .003,
switch at each later decision with probability .1, stay observed independently with probability .97
per visit and fail with probability .4 treated and .1 otherwise. Under the policy start treated
with probability .2 and keep the assignment. Thus truth at t is 1 − .2(.6)^t − .8(.9)^t.
The three logistic fits use a binary baseline, one fold, iterative hazard targeting and lower bound .001.
Count the supplied supported risks without boundary cells as in X353, then separately require positive
treated followers. A cell can be absent without being flagged. See src/cleverly/longitudinal/hazard.py:1063-1101
and sequential.py:5318-5337. This is an outcome-selected subset. Horizons share a draw.
The standard error of the hit fraction is the root sum of squared within-draw sums of
(hit minus fraction), divided by the number of estimates. The Wald column reconstructs X353's
symmetric interval. The hit column uses the actual endpoints.

witness.py on seed 100005 gives a miss at t=2 with six treated followers, pooled Kish 177.296
and zero boundary cells. The point is .330790, interval [.287274, .377408], truth .28.

The first 400 fits supply 1,139 of 1,200 intervals, 1,117 supported. In 351 fits there are
642 supported interior estimates, median Kish 142.11. Shipped and Wald both hit 568 (.885,
fit MCSE .015), respectively 304/351, 187/209 and 77/82 for shipped by horizon.
One interior estimate has no remaining treated follower. This reproduces the signal.
The disjoint confirmation below is for the size of the deficit.

## 2. Incidence and what is visible

The example reports influence_curve, supported by G62.three_node
(src/cleverly/_support_families/_hazard.py:227-239, docs/technical-reference/longitudinal-tmle.md:2361-2369).
The warning about positivity identifies 20% below .0147 at t=1 and says the interval misses
extrapolation uncertainty. SparseInfluenceWarning reports influence Kish 2 at t=2,
relative SD .783, estimated coverage loss .103. There is also a boundary warning at t=3 only
and nine learner deprecation warnings. The influence count is different from the history count
(src/cleverly/longitudinal/sequential.py:1435-1442, estimator.py:5522-5579).
This is a conflict between the affirmative support record and warnings.

Use incidence.py on each named batch. S counts supported estimates with intervals.
I restricts S to no boundary cell. Thin means 1–19 treated followers at t in I,
before accounting for policy mass. Fits count once if any horizon qualifies.
These are controlled scenarios, with no population prevalence implied.
Run ordinary.py for n=2,000 controls. Additionally run repro.py small 4100000 500 .1 .2 .4 0 200
and repro.py overlap 4200000 500 .04 .2 .4 0 300. Bound 0 in the command selects auto.

| batch | fits | S | I | I hits | thin | thin hits | thin fits |
|---|---:|---:|---:|---:|---:|---:|---:|
| rare | 400 | 1117 | 642 | 568 | 641 | 567 | 351 |
| small | 500 | 273 | 273 | 258 | 117 | 108 | 117 |
| balanced | 400 | 1200 | 1200 | 1142 | 0 | 0 | 0 |
| overlap | 500 | 588 | 569 | 520 | 557 | 508 | 446 |
| modest | 400 | 1189 | 1072 | 1038 | 62 | 59 | 57 |
| minor | 400 | 1182 | 663 | 620 | 634 | 595 | 351 |
| light | 600 | 1448 | 1187 | 1126 | 1177 | 1116 | 548 |
| moderate | 400 | 815 | 543 | 524 | 342 | 329 | 222 |

Run repro.py light 4400000 600 .02 .1 .4 0 500 for an intermediate-sized control with a
smaller policy share. Its 8 zero-count I estimates and minor's 29 are outside thin.
The 2,000-row settings (p, q, h) are balanced (.3,.2,.4), modest (.02,.1,.1),
minor (.003,.01,.4) and moderate (.01,.05,.1). Minor alone uses .001 in place of auto.
One light fit has a convergence warning and stays in the denominator.

engines.py 100 uses the same rare law and a linear pseudo regression. IPSI tilts initial odds by
.2(.997)/(.003 × .8), giving the same population treatment probability, then keeps treatment
(src/cleverly/longitudinal/estimator.py:13914-13954). Of 100 attempts per engine, all 297 risks
returned by each of iterated-mean LTMLE, SDR and IPSI are experimental. Seed 4300029 has
no treated subject at visit one. The first two refuse, and the IPSI treatment learner needs two classes.
Seed 4300000 has four treated followers at visit one and Kish 73.48, 73.48 and 185.79 respectively.
Pooling hides the part there too, without showing a supported-label error on those routes.

## 3. Smallest repair to try

Keep the point and interval. There is no numerical identity error in the pooled count.
At t=1 even in the simpler case of two independent binomial means with fixed sample sizes,
the variance is q² h1(1−h1)/m1 + (1−q)² h0(1−h0)/m0 by independence.
Counts alone cannot supply the two hazards. With a small m1, the treated term could be
negligible or dominant. Multiplying the entire variance by a correction for m1 has no
such derivation. The existing sequential rule explicitly excludes the point leverage
correction (estimator.py:5540-5548). These data establish neither a new calibrated interval
nor a reason to suppress all intervals. Test demotion to experimental only.

First screen on the stay law, restricted to I with m>0. Split by initial policy branch,
count observed uncensored followers through t, and for q strictly above .01 flag m below 20.
Here the untreated branch is large. Show 5 and 10 as sensitivities, not fitted cutoffs.
Keep the pooled check. Do not touch a zero path (X355), a boundary supplement (X353)
or X334's sparse arms. A screen that costs supported labels on ordinary covering fits
requires an owner decision. No automatic floor choice.

## 2a.1. Can it work at all?

check.py takes the batch names. Eligibility is the intersection of I and m>0. For any target c
and H hits in N eligible intervals, even a screen that knew each miss would have to demote
at least max(0,N−floor(H/c)) estimates to leave a nonempty fraction c or better.
This is a best case, never a proposed selector. At .92 and .95 the first batch needs 25 and
45 respectively. A more realistic oracle keeps eligibility, uses the true surviving branch
mass q(1−h)^(t−1) above .01 and expected count np(.97)(.9 × .97 × (1−h))^(t−1) below 20.
Both factors follow by multiplying the initial choice, retention, observation and survival chances.
Compare at the reported node. These are screens of the problem node, without propagating
a flag to later readers, so downstream costs could be higher.

Each entry counts distinct fits losing a label / labels lost / lost labels whose interval hits.

| batch | eligible hits/total | below 5 | below 10 | below 20 | oracle 20 |
|---|---:|---:|---:|---:|---:|
| rare | 567/641 | 242/300/272 | 348/611/542 | 351/641/567 | 351/641/567 |
| balanced | 1142/1200 | 0 | 0 | 0 | 0 |
| small | 258/273 | 0 | 2/2/2 | 117/117/108 | 273/273/258 |
| overlap | 520/569 | 22/22/17 | 190/211/189 | 446/557/508 | 454/569/520 |
| modest | 1038/1072 | 0 | 0 | 57/62/59 | 0 |
| moderate | 524/543 | 0 | 2/2/2 | 222/342/329 | 264/543/524 |
| minor | 595/634 | 0 | 0 | 0 | 0 |
| light | 1118/1179 | 247/277/261 | 521/846/803 | 548/1177/1116 | 548/1179/1118 |

The count fails even with truth. The oracle empties both rare and light. Floors 5 and 10 leave
295/341 and 25/30 hits in rare. This is selection, not a repaired interval. Try a second screen
that asks whether the sparse branch carries most of the variance under equal hazards.

### Second screen and stop

At t=1, with no earlier decisions, let b denote observed untreated subjects and m observed
treated subjects. Require both positive, m<20, q>.01 and q²/m > (1−q)²/b.
This compares the branch terms under equal conditional variances. The truth version
uses the same guards and multiplies each side by its known hazard variance, h(1−h)
and .09. It knows the variance terms for the simple stratified means on this law.
Neither is claimed to be the variance decomposition of the targeted fit. check.py
replays treatment and observation and verifies m. A first-visit loss already fails the test.

| batch | first hits/total | majority screen losses/hits among losses | truth losses/hits among losses |
|---|---:|---:|---:|
| rare | 304/351 | 351/304 | 351/304 |
| balanced | 382/400 | 0 | 0 |
| small | 258/273 | 5/5 | 117/108 |
| overlap | 418/453 | 422/387 | 441/406 |
| modest | 366/385 | 0 | 0 |
| moderate | 257/263 | 0 | 0 |
| minor | 324/351 | 0 | 0 |
| light | 508/541 | 14/13 | 523/491 |

The second screen removes 5/273 small and 14/541 light first-visit labels. There are
253/268 and 495/527 hits left. In light, the oracle removes 491 hits and 32 misses.
In small, every loss under the feasible rule is a hit. These are descriptive controls,
not calibration verdicts. Covering an individual draw does not establish calibration.

Stop after two failures. Leave current labels and warnings pending the owner's decision on
whether the above costs are acceptable. No plan, study declaration, registered-row screen
or implementation. No claim about other supported laws or compositions.

Three concrete inputs (see CSV rows). The first is a false reassurance and the next two are
ordinary label losses even under the second rule.

| seed, t | m | pooled Kish | estimate | interval | truth |
|---|---:|---:|---:|---|---:|
| 100005, 2 | 6 | 177.30 | .33079 | [.28727,.37741] | .28 |
| 4100002, 1 | 9 | 126.82 | .18338 | [.11958,.27075] | .16 |
| 4400002, 1 | 5 | 295.91 | .11718 | [.07885,.17071] | .13 |

## Disjoint confirmation and timing

Of 3,200 attempts, 10 refuse the initial treatment path (seeds 3570006, 3570944, 3571125,
3571487, 3571988, 3572315, 3572876, 3572900, 3573015, 3573188). The other 3,190 fits
supply 9,152 intervals, 8,978 supported. I contains 5,071 estimates from 2,779 fits.
Shipped coverage is 4,515/5,071 = .8904 (fit MCSE .0050), Wald 4,491/5,071 = .8856
(.0051), median pooled Kish 139.30. Shipped by visit is 2402/2779, 1525/1685 and 588/607.
Selection varies by visit. Do not read this as unconditional coverage.

Excluding nine zero counts leaves 4,506/5,062. To leave .92 or .95 requires at least
165 or 319 perfectly chosen misses removed. At 5 the screen removes 2,350 including
2,162 hits and leaves 2,344/2,712. At 10 it removes 4,817 including 4,290 hits
and leaves 216/245. At 20 both screen and oracle remove all 5,062. At the first visit
the majority screen and its oracle each remove all 2,779. No surviving denominator
means no coverage claim.

The first pass of rare.csv spans 46.469 CPU seconds from completion of seed 100000 to
completion of 100112, including attempts later replayed. This is .415 CPU seconds per attempt,
about .37 CPU-hours for 3,200 attempts before startup and replays. Study budget 0 at stop.
