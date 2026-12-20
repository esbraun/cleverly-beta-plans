# Independent SNMM study with correctly specified GLMs

**Prospective declaration, 2026-12-19.** Pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
Only the [excluded pilot](briefs/R-sn-pilot.md) has a proposed executable
assignment. Independent review and coordinator release are still required.
No production, rerun, or registered study is authorized. No results from
the pending r04b confirmation informed this design.

## Question and prior evidence

When the observed blip cells barely clear the information floor, do the
**issued, supported** 95% pointwise intervals cover the A1 intercept and
A2-by-A1 modifier at their nominal level with all GLM nuisances correctly
specified? These two endpoints alone form a new family. This is a different
observed-data law and a separate decision from [r04b](R-long-sampling.md).
Never pool, confirm, cancel or revise an r04b conclusion using this study.

[X165-F10](../library-audit-2026-12-06/findings/X165-F10.md) concerned nearly
deterministic treatment on a binary feature's rows. The first audit's
r04b outcome regressions include nonlinear propensity terms absent from
a main-effects Gaussian GLM. The library explicitly conditions inference
on nuisance rates. Its five-fold decision study assessed admitted bands
against [.92,.98] (`tests/studies/snmm_few_folds.py:100–107`).
Its r04 grid has the opposite rare level
(`tests/studies/snmm_cell_floor.py:477–483,499–503,557–560`).
This study tests exact nominal coverage as required by the follow-up audit.
A nominal alarm can coexist with passing the published tolerance.
Distinguish the point-of-use warning, label, documented limits, and
frequency of issuance before claiming a defect. A signal here would not
identify a particular line of variance code as the cause.

## Generating law, intervention and nuisance roles

Each original sample contains 2,000 iid people with mutually independent
innovations. Write A=A1, B=A2. Draw W Bernoulli(.5), A Bernoulli(p) with
p=.25+.5W, L2=W+A+U, B Bernoulli(g) with g=.5+(r−.5)A, and
Y=W+L2+A+(.5+.7A)B+V. U,V are independent standard normals.
Set d=.0005141505829491666, r=1−2d for the rare law. This constant matches
only the earlier rare-cell mass. The independent dense control has r=.5.
W confounds the first treatment. The second assignment is randomized
within A, deliberately removing dependence on continuous L2. This lets
both outcome means be exactly linear while retaining confounding, a
mediated contribution to the first effect and effect modification.

For fixed noises Y(a,b)=2W+U+V+2a+.5b+.7ab. Sequential exchangeability
follows from independent treatment innovations. With future treatment
at reference zero the first blip is 2a. The second is (.5+.7A)b.
The main targets in order are `blip[A1:1:intercept]` = 2 and
`blip[A2:1:A1]` = .7. Use `blip[A2:1:intercept]` = .5 and
`ate_regimen[a vs n]` = 3.2 as descriptive controls. The fixed-noise
differences also apply to selected samples. All coverage is evaluated
against these original parameters.

Use `StructuralNestedMean({"a":1,"n":0}, reference="n", blip_features={1:[],2:["A1"]}, outcome_learner=GLM(family="gaussian"), treatment_learner=GLM(family="binomial"), n_folds=5, random_state=fit_seed)`.
Pass `outcome="Y", treatment=["A1","A2"], baseline=["W"], time_varying=[[],["L2"]], family="gaussian"` to fit.
One split, no weights, clusters or missingness, default options otherwise.
Read the pointwise public CI. No inference on simultaneous bands.

The pinned implementation at `src/cleverly/longitudinal/structural.py:517–610`
regresses Y on each history, then the unknown factors in each current
or later treatment coding on that same history. The Gaussian regression
slot defaults to the outcome learner. All four treatment regressions
are binary. Let M=.5(1−p)+rp.

| time and history | variable regressed | population mean | model |
| --- | --- | --- | --- |
| 1, W | Y | 2W+2p+.25(1−p)+1.2rp | identity |
| 1, W | A | p | logit |
| 1, W | B | M | logit |
| 1, W | AB | rp | logit |
| 2, W,L2,A | Y | W+L2+A+.25+(1.2r−.25)A | identity |
| 2, W,L2,A | B | g | logit(g)=A logit(r) |

At time two the product mean is **A times the same B prediction**.
At time one it is its own regression and generally differs from pM.
Binary W saturates every time-one mean on its link scale. The displayed
time-two formulas hold for every real L2. The innovation U gives a
full-rank design. Treatment probabilities are interior and r stays fixed
with n. In particular the own residual second moments are E[p(1−p)]
and a sum of rank-one matrices on (1,0) and (1,1) with positive weights
.5×.25 and .5r(1−r). Thus each fixed-law regression has nonsingular
population information. Correct model classes remove a specification
objection. They do not guarantee accurate nuisance fits in six-row cells.
The target assumptions and score definitions are those in
`docs/technical-reference/structural-dynamic-effects.md:53–86,121–175,221–226`.
All truth and selection arguments here follow by substitution or counting.

## Selection and sampler

Let K count (A,B)=(1,0). Under the original rare law K is Bin(2000,d).
With features (1,A) the two cell vectors span the two coefficients.
For binary counts u,v each cell's information uv/(u+v) is strictly
smaller than either positive count. Missing levels fail first. The floor
of five therefore implies K≥6 on any issued target. Check both A strata
and the node-one marginal independently, then each training complement
(`structural.py:2844–2865,3032–3109,3363–3392`). Do not turn off a guard.

Draw K from its exact truncated PMF on 6…2000. Conditional on the rare
indicator vector, histories in the two groups are independent with
probabilities proportional to the eight masses P(W,A,B) within group.
Draw K hits and 2000−K misses with replacement and permute uniformly.
Append independent U,V and compute L2,Y. This factorizes the iid product
law conditional on K≥6. Use ordinary iid draws for dense. Do not condition
the sampler on the fit. Treat each independent attempt, including its
split seed, as one observation. Let I denote supported issuance for a
specific endpoint. Then P(cover | I,K≥6)=P(cover | I). Multiply only
the conditional issuance probability, its MCSE and its exact limits
by T=P(K≥6)≈.000682492276 for population issuance. An accepted below-six
fit invalidates this inference. Never pool laws, targets or stages.

The unstratified split has five blocks of 400, independent of K
(`src/cleverly/learners/crossfit.py:1280–1359`,
`structural.py:1958–1968,2014–2018,2094–2136`). The exact probability
that all rare rows belong to one block, conditional on K≥6, is

    D = 5 P(Bin(400,d)≥6) (1−d)^1600 / T
      = sum_k P(K=k | K≥6) 5 choose(400,k)/choose(2000,k).

These events are disjoint. Every other treatment cell has mass at least
.25. Counts at least 50 on the other three cells guarantee all three
information checks for K≥6. The remaining structural exclusion probability
is bounded above by [3 P(Bin(2000,.25)≤49)+15(.75)^1600]/T < 1e−100
by a union bound on small cells and empty training cells. **1−D is
an upper bound on issuance.** Learner failures, conditioning checks,
support and status may further reduce it. Retain and report all such
losses. No guarantee of exact issuance from a binomial count.

Before reading estimates reconcile every ID, digest, seed, count and fold.
In each rare stage check K=6 frequency with the exact two-sided Bin(R,
P(K=6 | K≥6)) test, clumped frequency against Bin(R,D), and pooled W=1
among rare rows conditional on their count against Bin(sum K,.75).
Each p must exceed .001. Compare the actual split exclusions with the
observed training counts. On the same denominators, require rejection
for K stuck at six, every draw clumped, and W stuck at zero among hits.
Controls test different aspects of the sampler. Hold interpretation on
failure, missing IDs, mismatched labels, warnings inconsistent with the
fitted ratios, or unexplained refusals. Do not redraw.

## Frozen future streams and error accounting

| law | attempts | data seed base | fit seed base | bootstrap seed |
| --- | ---: | ---: | ---: | ---: |
| rare conditional | 16,000 | 73165000 | 74165000 | 75165000 |
| dense ordinary | 2,000 | 73265000 | 74265000 | 75265000 |
| rare fresh, only when triggered | 64,000 | 78165000 | 79165000 | 80165000 |

Add i=0…R−1 to the first two bases. Use a fresh NumPy default_rng for
each frame. The [pilot driver](probes/R/sn_correct.py) fixes the draw
order. No pilot seed is eligible. Demand a separate reviewed production
worker and reader. On an eligible supported issued denominator m≥500
count inclusive hits H against unrounded limits. Let h be the greatest
integer with P(Bin(m,.95)≤h)≤.0002, and b=floor(sqrt(.0475m)).

* H<h−b signals directly. H>h+b gives no alarm.
* At |H−h|≤b, on either side, require one independent fourfold sample
  for the triggered targets only, shared if both trigger. Require the
  fresh result itself to have H≤h at its own m. Report both separately.
  No pooling, third look or new endpoints.
* Two targets, at most two tests each, family false-alarm bound .0008
  by union bound. No transfer of unused budget. Integrity screens can
  stop interpretation and never create a finding.
* No coverage rate on any subset below 500. Report m and shortfall.
  No clearance below 1,600. A non-alarm is not equivalence.

The [pilot](probes/R/sn_correct.py) computes deterministic operating
characteristics before any fits. For issuance ρ and conditional coverage q
it mixes exact binomial probabilities over m~Bin(R,ρ). Given m the hits
are Bin(m,q). Average the direct, near and fresh probabilities separately,
then use direct + near × fresh. Bound numerical truncation by omitted
binomial mass on both stages. Evaluate ρ=1−D, .99, .90 and q=.95, .945,
.94, .936, .92. The pilot must verify final per-target power >.95 at
q=.94 for the first two issuance scenarios, and false alarm ≤.0004
at .95. This calculation assumes successful integrity checks. It does
not assume independence between targets. At full issuance nominal
coverage MCSEs are .00172, .00487 and .00086 respectively in table order.
The null test and power sums use no simulated results.

## Reporting and mutations

Report flow from attempt to refusal by cause, crash, returned, withheld,
experimental issued and supported issued for each target. Record K,
all cell counts and training complements, warning classes, identification
ratios, support reason, status, scale, effective df, point, public SE and
CI, and separate diagnostic values. Verify public values against the
frame when present. Suppress inference after any nonfinite, reversed or
misclassified result until review. Give descriptive strata by warning
and K=6 versus K>6. No subgroup alarms. For each rate give numerator,
denominator, estimate q, sqrt(q(1−q)/m) and exact central 95% binomial
limits. Record bias, SD, bias MCSE SD/sqrt(m), mean SE, mean SE/SD,
bias/SD and RMSE. Use 10,000 whole-attempt bootstrap draws per law and
stage, common across targets, reapplying masks. Give bootstrap SD and
99% percentile limits for ratios, RMSE and paired mutation differences.
Flag undefined draws and suppress affected limits.

On every otherwise reassuring eligible comparison halve both endpoint
distances and SE. Require hits≤h and half-SE ratio upper 99% limit <.93.
Add half the original subset SD to every point, fixed over resamples,
and require the signed standardized bias's 99% interval wholly outside
[−.1,.1] and RMSE to rise. Give paired coverage-change MCSE from
the sample SD of within-attempt indicator differences divided by sqrt(m).
A failed control makes reassurance inconclusive. Preserve any numerical
alarm. Review dense and secondary controls before claiming specificity.
This law cannot isolate a causal effect of the original nuisance choice.

## Independent resource budget

Reserve one 8-vCPU, 32-GiB private VM for one hour for the excluded pilot.
No automatic production authorization. For later planning reserve separate
worker time for 18,000 fits and, if needed, all 64,000 fresh fits plus
two readouts. At an illustrative .25 s per fit, ×1.5 reserve and seven
workers this extrapolates to 965 and 3,429 seconds of ideal parallel
compute. Replace that illustration with the slowest pilot time per
law ×1.5, measured startup, verification, checkpoint and upload costs
before release. Use ≤7 single-thread processes, 1.5× measured high-water
memory plus supervisor and OS, ≥3 GiB free. Partition fresh VM assignments
into ≤45-minute projected windows, hard stop by 55 minutes. Freeze
disjoint ranges and a complete conditional budget before dispatch.
Checkpoint to private storage at least every five minutes and after
each block. Keep partial and failed IDs. Never regenerate a started ID.
Require foreground polling through shutdown and independent verification
before cleanup. Any new result needs its own independent findings review.
