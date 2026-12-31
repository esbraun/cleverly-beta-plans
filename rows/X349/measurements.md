# X349 measurements on e49b9c952b3026de6be2016a69c40fd1f954fa05

## 1. Reproduction

Run probes/count.py 300 with tmle/src and tmle first on PYTHONPATH, one numerical thread.
probes/reproduce.py follows X343 probes/laws.py:102-109 and probes/sim.py:82-106.
Seeds 0 to 299, 600 independent people, two fair independent treatments, independent
binary modifiers (.5, .3), cost Uniform(0,2) with probability .05 and zero otherwise.
The contrast standardizes always minus never at the population modifier frequencies.

Exactly 43/299 public intervals, one refusal at seed 264 (all always followers zero),
256 withheld. Applying ±1.96 times the diagnostic SE by hand gives 244/256 (.953125)
containing zero. The raw curve calculation agrees in count. This reproduces the
observation, not its attribution. All 256 have separated_score_plugin. The internal
combination loads on an unread direction in all 256, including 190 with silent share
at most .10. The two checks overlap. A count of internal releases is insufficient.

## 2. Frequency and user impact

These are per-law frequencies, with ordinary defaults except for the explicit learners,
bounds, design and options in reproduce.py. There is no installed-user denominator.
count.py 300 and count.py 100 interior give

| outcome | risk | fits returned | public CI withheld | loads and share ≤ .10 |
| --- | ---: | ---: | ---: | ---: |
| cost | .05 | 299 | 256 | 190 |
| binary | .05 | 299 | 256 | 191 |
| cost + .5, bounds (0,3) | .05 | 100 | 81 | 66 |
| cost + .5, bounds (0,3) | .50 | 100 | 0 | 0 |
| binary | .50 | 100 | 0 | 0 |

Binary also refuses seed 264. Both unshifted rare laws withhold every missing
interval for separation, even under the identity working link. The targeting
score has its own boundary check (src/cleverly/longitudinal/estimator.py:7201,7699).
Seed 0 gives cost −.03421518 (diagnostic SE .02557504), binary −.01435946
(.01840014), experimental, separated_score_plugin and targeting warnings.
The shifted cost gives −.03904980 (.02527134), experimental,
few_deciding_units_plugin. The point remains. Access to .ci raises CapabilityError
(src/cleverly/inference/influence.py:3711), no inferential SE or p-value.
The fit warns on individual coefficients. Run reproduce.py to see the warnings.

S3 by external-review/external-follow-up-audit.md:433-436. A discrepancy between
the two screens and a potentially misleading few-units explanation on an ordinary
request, with no wrong reported number established by the finding.

## 3. First candidate A

In a full rank identity working model with one design row per term (after
deduplication), each with observations of positive weight, omit only the
constant-cell unread entry. Retain X343, including the existing strict >.10
test, and all independent safeguards. No change to empty cells, other links,
other extrapolation or separated targeting scores. Test first on the complete
longitudinal case. oracle.py temporarily replaces the call at
src/cleverly/longitudinal/msm.py:919 for that case only. It is not a general patch.

## 2a.1. Can A work at all?

On the shifted rare cost the goal is at least one release and ≥.93 conditional
coverage (62 hits of 66). oracle.py 100 compares identical seeds, masks, critical
values and safeguards. Of 100 fits 19 stay shown with identical limits, 15 stay
withheld, 66 are added and 66 hit. Seed 0 gains [−.103505,.016207], experimental,
sparse_arm_plugin. Paired smoke 18.72 CPU seconds. This is a feasibility check only.

The oracle uses the known conditional mean .55 at both nodes, assignment chance
1/4 per path, and true path variance v=.05×4/3−.05². With both treatments
independent of outcome and modifiers, the standardized truth is zero. The two
path residuals are disjoint, each scaled by four. Their difference has mean zero
and variance 16×(1/4+1/4)v=8v. Earlier increments vanish. Using their sample
mean ± the same critical value times sqrt(8v/600) hits 64/66. Keeping the actual
centre and using that SE also hits 64/66. The original boundary law cannot gain
these intervals under A because separation stands.

## 2a.3. Attack design

Use a stratified experiment, four equally allocated treatment histories per
modifier pair, 100,20,20,8 observations per history respectively. Condition on
allocation and the other observed cells (balanced .45/.55). The target is the
never mean standardized to a fixed population mixing 00 and 11 at .926 and .074.
These are positive-weight cells. Randomize the two relevant never outcomes
independently, .02/.98 and .01/.99 respectively, with equal probability.
The target is .5. Baseline covariates are only the two modifiers. The two
binomial sufficient counts are the only random inputs. Conditional on all eight
small outcomes agreeing, the centre moves by ±.03626 just from that cell.
Check the public limits under A by enumeration. With no silent cell A and main
are identical, so the added mass is at most 2/256 + 2/2^100.

### A fails

probes/enumerate_cells.py fits main and A on both endpoints of the small
count and every large low count from 30 to 70. See probes/enumerate_cells.csv.
All 82 are new public intervals. The probability shown there is .007812249.
Miss mass alone is .001085257, hence even crediting *every* untested possible
release as a hit gives coverage ≤.861088. This is an exact binomial sum, with
no Monte Carlo threshold decision. At 60 low and eight low the true .5 lies
above [.288827,.463450], point .374844, reported silent share zero. This
disqualifies A on its own. The tenth rule for previously shipped estimates
does not change.

## 2a.2. Routes and boundary checks for A

probes/routes.py uses the 60/8 low-count case. These are individual witnesses,
not estimates of repeated coverage. Main withholds all. Limits below are for A.

| input | point | limits or result |
| --- | ---: | --- |
| shuffled or serialized and loaded | .374844 | [.288827,.463450] |
| every third row double weight | .377498 | [.285463,.472777] |
| zero weight on the only exception in the small cell | .374844 | [.288869,.463406] |
| 16 IDs, index modulo 16 | .374844 | [.341461,.408227] |
| same with delete-cluster refits | .374844 | [.341495,.408193] |
| cost and bounds ×100 | 37.4844 | [28.88265,46.34496] |
| two folds, two repeats | .376559 | [.288268,.467532] |
| two folds, one split | — | MethodConfigurationError both ways |
| all .5 on main | .5 | constant_node_plugin |

All returned labels here are experimental. A zero-weight exception cannot supply
variation. The clustered examples use a fixed grouping of the witness, with no
claim of a cluster law. Main gives jackknife_refit_plugin for the refit.
The boundary example in section 1 has a targeting warning as well as a
withholding status. Neither candidate overrides separation, nonconvergence
statuses, absent cells or a constant arm.

Source trace under src/cleverly, from searches for constant_cells, Unread,
extrapolates, _coefficients_on_constant_cells and the status writers.

- longitudinal/msm.py:919,1312-1329,1359,1590 (targeted and projected fits),
  longitudinal/hazard.py:6219 (cause blocks), longitudinal/blip.py:900,924.
  Only the targeted complete identity case is prototyped. The direct contrast
  call is longitudinal/estimator.py:2968,3014. The score check at :7201-7212
  reads the targeting columns independently.
- inference/_projection_leverage.py:843-895,921-940 combines unread loadings,
  lost variance and X343. Empty cells at :2027 and missing score directions
  at :1773 share the representation. Globally editing Unread.loads would be
  unsafe. inference/_silent_outcomes.py:370-419 nets missing variance.
  inference/influence.py:1174-1229 combines gradients within each split.
  inference/cluster_jackknife.py:667-670 also reads extrapolation. See
  longitudinal/estimator.py:8048,8213,8414 for refits and
  estimators/serialize.py:322,347 for stored copies.
- Separate point paths estimators/tmle.py:12311,12340,12423,13283-13397
  and effect_curves.py:3046-3058 apply a per-coefficient inverse design
  check, before combining estimates. No change there. The zero-mass fold
  update in estimators/tmle.py:11855 and the alternation convergence metric
  in estimators/targeting.py:918-940 are separate. No change to clipped
  bounds, other links, X343 or X345.

## Second candidate B, fixed before testing

For independent equally weighted complete cells in this stratified design
retain A and additionally charge the maximum variance for every silent mean.
For Y in [L,U], E[(Y−L)(U−Y)]≥0 gives Var(Y)≤(U−EY)(EY−L)≤(U−L)²/4.
Thus independent silent cells with fixed loadings b and counts m contribute
at most H = sum b²(U−L)²/(4m) before selection. Require H/(V+H)≤.10
for V equal to the squared diagnostic SE. Multiply both distances of A's
limits from its estimate by sqrt(1+H/V). No release for V≤0 or without
finite bounds. In this test H=.074²/32. This deliberately covers even a
worst-case noise variance in the small cell. It cannot by itself bound a
conditional shift. Compare on exactly the same subset with true unconditional
variance and the same critical distances in SE units. The target stays .93.

## Stop, 2026-12-30

B fails. probes/bound.py checks all fitted centres against the cell means,
then uses the stored public limits. Worst shares .078856 to .092488 pass
throughout. True variance .002139973154 has only .0767993 in the small
cell. B misses with probability at least .00076875479 per fit, giving
coverage ≤.901600 among additions. Substituting the true unconditional
SE gives the same bound. At 60/8 low the widened limits are [.285073,.467316]
and with true SE [.284009,.468412]. The probability calculation uses
independent binomial counts, with rows in canonical order within cells.
Three independent 4,000-draw blocks for each endpoint, using the table and
counting untested tails as covered, give .8530–.8680 for A and .89625–.90575
for B. The exact bound above includes even releases at a constant large cell.

The small cell is observed at a distance of sqrt(8) of its own standard
errors from its mean when selected. Its sign varies across the two endpoints.
The variance calculation before selection misses that condition. A lower
label does not repair conditional coverage.

Keep current withholding and the diagnostic number. An owner could instead
commission a separate method that accounts for selection, or restrict the
question to a narrower target. Neither has release evidence here. No plan,
code, registered-row screen or study budget after the second failure.
The enumeration took 13.98 CPU seconds for 82 pairs, about .0039 CPU-h,
excluding imports. No study launched. The evidence above uses the replacement
revision only and no external theorem.
