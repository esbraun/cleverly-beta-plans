# X315 mechanism diagnostic

Rev 2, 2026-12-23

This is a paired **development** diagnostic. It changes no gate, registry, learner, study record or library
default. Review the declaration, its design test and the driver together before even smoke runs.
The comparison is fixed before any new draws. No choice among block sizes by observed coverage,
gate crossings or seed subsets. The only proposed production change is in [the plan](plan.md).

## Question and estimable distinction

Does varying the minimum number of positive-weight carriers change the **level noise** added
by F18, or mostly change which heterogeneous scores share a level? Start with design I, J=1,
untreated mean. Release evidence and links are in [scope](scope.md). The existing diagnostic
at cleverly-tmle `b8da26d12e79ef2aeb272c4f4359bf7341aab83f`,
`tests/diagnostics/x315_calibrated_variance/run.py:29-77`, refits on/off, with only the
parametric case-cohort arm. Leave that file and reading intact. Use a sibling module, with a
dedicated design test, keyed draw records, summary, machine verdict and metadata.

For each draw use identical data, fitted nuisance seeds, target order, weights and bounds.
Read the following versions through the real reported target path. A fresh fit per version is
safe. A replay must prove equivalence to a refit on the smoke keys for each law and variant.

* **Raw**, suppress calibration as the existing probe does, without altering targeting.
* **20**, untouched pinned code. Also reproduce this independently through the diagnostic
  override on the smoke keys. Override the symbol actually read in `estimators/tmle.py:9989`,
  or the argument at its callee, in a process-local context restored on error. Do not alter the
  status floor. Use **80** and **160** with only that argument changed. The former is an
  intermediate precision check. Neither is chosen by the run.
* **Guarded** is the exact plan §3 rule, including the fit-wide support transition
  veto for every arm and oriented pair. Compare the count, concentration and branch
  decisions with a separately computed check before reusing any identical full version.
  Tabulate each branch and reason, including no changed partition. Save all settings even
  when the changes have the opposite sign.
* **Fixed-partition bridges** below for 20 and 160. On the primary J=1 arm additionally
  refit through these level factors, holding all targeting, observed rows, case weights,
  alignment and design transformations fixed. These are diagnostic substitutions only.

A block B has weights w, bounded shape s, arm indicator I and mass M. For an ordinary sample
let p be the true carrier probability at each W. For the two outcome-dependent designs also
compute q=P(A=carrier|W,Y) by Bayes from their population g and Q, with the observed binary
outcome likelihood. This is unchanged by ascertainment conditional on W,Y. In ordinary samples
use q=p. Use the population label order, and for a binary pair use the carrier's probability.
For multi-arm use the actual population probability order low, medium, high, distinct
from the sorted outcome codes (`src/cleverly/datasets/synthetic.py:1810-1817`).
For each k freeze the *actual* partition selected using I, including its tie decisions.
Keep the full two-phase cohort and all filled zero-weight rows in the production fit,
ranking and calibration replay (`estimators/two_phase.py:887-920,1799-1802`).
Evaluate p, q, ranges and all truth diagnostics only on measured positive-weight
rows. Slice before computing contributions, never impute truth for filled W2 or A.
Compute

    T(z) = sum_B w z/s / M
    T(I)-1 = [T(I)-T(q)] + [T(q)-T(p)] + [T(p)-1].

The first term is realized assignment residual, the second the outcome composition of the
weighted block, the third the fitted/bounded shape discrepancy on its covariates. This is an
identity, not a mean-zero decomposition conditional on selection. In particular the fitted
score, block boundaries and phase-two tilt can all depend on the data. Retain these dependencies.
Report weighted means and RMS of each piece, all cross-products, and the same decomposition
of the row factors after subtracting the 160 value from the 20 value (join on row and carrier,
never level id). Report actual and effective carrier mass, within-block true-score range,
weight dispersion, M, positive carrier count, blocks, bound hits, cap hits, unsupported rows and
mass share in the first level. Use weights w/M_total for summaries across rows of one arm,
then one vote per draw. For nonpositive mass or no carrier use the library fallback, identify
it and omit that block from ratio calculations with its excluded mass shown.

For the J=1 refits use s*T(q) or s*T(p) in place of s*T(I) on the same levels for **all**
mean arms. Keep the same cap, numeric bounds, curve and count plumbing. Record the final
log reported SE for each version. For z in I,q,p let D(z) be log SE at 20 minus log SE at
160. Report the telescoping split D(I)-D(q), D(q)-D(p), D(p). The first two together give
the observed frequency contribution on fixed partitions, the last the remaining effect of
grouping varying fitted-to-true levels. This order is fixed. Interactions go to the first
term removed. A large composition term or a change only through leverage precludes attributing
the whole effect to binomial reciprocal bias. No general unbiasedness claim follows.

### Isolate partition selection

On J=1 EY0 only, separately sort on the **population** score and use its population shape,
with the design-I weights. For each k=20,160 form one PAVA partition on the evaluation
draw and one on an independent sample from the same design (purpose 4). Transfer the latter
by midpoints of adjacent terminal score ranges and infinite outer endpoints, ties to the
left. On each evaluation partition compute, for u_i=w_i/s_i,

    H = sum_B { [sum_B u_i (I_i-q_i)]² - sum_B u_i² q_i(1-q_i) } / sum_i u_i² .

Include empty and zero-carrier levels with no fallback. In design I the rows are independent
given their sampled Y strata, and conditional on W,Y the carrier indicators are independent
Bernoulli(q). Hence conditional on those variables and an independent partition, H has
expectation zero even with heterogeneous q, unequal weights and variable block sizes.
The own-draw partition need not. Report paired differences in H, own minus transferred,
and changes across k with two-sided 99% paired intervals. A transferred result inconsistent
with zero triggers an audit. Attribute evidence to selection only if the own-minus-transfer
interval excludes zero and the transferred check is compatible with zero. A positive result
here is a witness on the population ranking, not an estimate of a selection-only fraction
of the fitted variance. When inconclusive report selection unresolved. This control makes
no independence assumption for fitted partitions. Test H by exact enumeration at two
rows, q=.5 and equal u, where a fixed block gives expectation zero and grouping only
like outcomes together gives a positive expectation.

## Law and cells

All paths here are in `tests/studies/` at the library pin. Use explicit fresh seeds in the
law generators, not the primary or property seed lookup. One sample per design and draw.
No folds on these fits. Read all 12 owner cells and their within-fit controls.

| Generator and fit | Sample, model and measured rows | Design check |
| --- | --- | --- |
| `_case_control_known_prevalence_law.py:3-34,61-78,171-172,203-225,241-282`, draw and fit case_control | Logistic g and Q in W1 normal and W2 Bernoulli(.4), prevalence .10. Fit both logits including the matching indicators. 2,000 cases, 2,000 or 6,000 controls. All four targets, including log RR. EY1 is the lower-sensitivity comparison. | Population means .1350138744 and .0518183493. Verify by independent integration. For each outcome y and arm a expected rows are n_y times the joint mass from integrating g_a times the observed-outcome likelihood divided by P(y). Cases receive .1/2000 each, controls .9/n0. |
| `_two_phase_tmle_law.py:175-240,273-290,386-403,435-466` | Same 4,000-row case-cohort shared by augmented declared, parametric and booster fits. Logistic treatment and outcome, logistic control sampling, all cases certain. Measure the ATE. | P(case)=.15 and P(selected given control)=.25 imply 600 cases and 850 selected controls. Integrate by arm with the actual nonconstant selection probability. ATE .0877072842. Keep second-pass weights and nuisance errors by route. |
| `canonical_multi_arm_tmle.py:102-127`, `multi_arm_common.py:29-89` | 1,500 rows, three multinomial arms, binary outcome. Registered primary with intercept-only Q and multinomial logit g, numeric bounds. Read nine estimands including all medium contrasts and low RR versus high. | About 500 per arm. Recompute by normal quadrature in the law's own label order. The primary Q deliberately misses covariate effects. Its residual conservative spread need not disappear. |
| `omitted_variable_bound_plugin.py:116-125,150-155,561-578,638-655`, `omitted_variable_bound_plugin_properties.py:111-142` | 1,000 rows, independent normal W, treatment logit −1.5+.3W1−.2W2+.1W3, linear Gaussian outcome. In-sample linear and logistic fit, g bounds .005 and .995. Read both ATC ends through parameter_rows, cf_y=cf_d=.5 and rho=1. Include ATE and ATT ends as secondary readings on the same fit. | About 189 treated and 811 controls. Integrate expit under N(−1.5,.14). Check unconfounded target 1.5 and both endpoints against the law routine. Keep refusals by target and reason. The base TMLE SE cannot substitute for the bound SE. |

Use the original nuisance arms. Recompute expected arm-by-outcome cells in the design test
with independent quadrature, verify the values above at published precision, and require
minimum expected count above 20 per observed arm by outcome for binary Y (continuous Y by
arm). Verify numerical convergence by doubling quadrature order. Positivity is pointwise,
not uniform on Gaussian tails. Record realized minima and truncation on all draws.

## Size, comparisons and decision

Use R=160 independent draws of each design (two case-control, one shared cohort, one
multi-arm, one unbalanced). Use distinct fixed-length entropy vectors
`[315202612, phase, law, replicate+1, purpose]`, phase 1 for smoke, 2 for development,
law 1 through 5 in table order, purpose 1 for data, 2 for fitting, 3 for any resampling.
Use the same fitting key for all versions of one fit. Preserve hard-coded deterministic learner
settings. Check for duplicate generated seeds within each role and against existing diagnostic
streams before release. Two disjoint smoke draws per design, never pooled. One final look.

The **mechanism test** uses unrestricted 20 and 160 only, on J=1 EY0. Require positive one-sided 99% paired
t lower bounds for D(I) and D(I)-D(p). This is an intersection test of a positive narrowing
and a positive observed-frequency contribution. No independence of tests is required.
At R=160, planning SD .060 per contrast and effect .020 log units, noncentrality 4.216,
critical value about 2.35. The normal approximation gives .969 per contrast and a joint
lower bound .938. The design test computes the noncentral-t powers and union bound
(minimum .90 jointly), plus sensitivity at SD .08 (about .79 each). These are explicit
planning alternatives, not estimates from the 40-draw table. Publish paired SDs, MCSEs
and intervals even on a miss. Check tails and the largest single-draw contribution.
A missing, nonpositive or nonfinite primary SE, zero paired variance, missing variant, failed
identity or unaccounted key invalidates the decision. No sample extension. The 80
trajectory is descriptive. D(I)−D(p) includes composition. Passing supports an
observed-frequency contribution, never assignment noise alone.

### Guarded progression

There is a second, binding **relevance screen** before proceeding. On **each** of
the 12 exact owner keys in plan §5 compare untouched 20 against Guarded on the
same 160 planned data and fit keys. Never use unrestricted 160 here. Require the
following for every target. Report both signs of moves and all failures. No
coverage claim comes from this diagnostic.

1. A numeric pair requires both registered readings to exist, be finite and have
   positive SE. For means and contrasts use the study's own reported numbers,
   including its log transforms for ratios. For OVB use the unscaled end-specific
   SE from `omitted_variable_bound_plugin.py:1134-1158`, with the property study's
   two-sided coverage (`omitted_variable_bound_plugin_properties.py:84-100`).
   Keep the package's leverage-adjusted one-sided limits separate. A declared
   refusal is an explicit keyed row and does not count as a numeric pair. Require
   ≥144 numeric pairs per key, all 160 for the primary J=1 EY0. Require identical
   refusal masks and reasons for 20 and Guarded. A lost row, duplicate, unknown
   exception, invalid numeric output, missing branch decision, or any unexplained
   support transition fails closed. Never replace or reseed a draw.
2. For a positive-weight carrier row i define its membership as the set of original
   **positive-weight carrier row ids** sharing its terminal level for that calibrated
   arm or pair. Compare sets, not integer level ids, block counts or PAVA labels.
   On numeric pairs count a changed draw only when Guarded takes 160 and at least
   one such set changes in a component the target reads. For a mean use that arm
   alone. For an ATE, RR or OR inspect both signed marginal components and take
   their union of change events. For both ATC bounds use the carrying treated arm
   on the ordered pair, not the flat reference, a marginal partition or another
   parameter. For ATT use the carrying reference. Require ≥80 changed draws **of
   all 160 planned keys** per owner target. Show component counts separately.
3. Require the paired mean of log SE(20)−log SE(Guarded) over **all numeric pairs**
   strictly positive, finite and defined, with paired SD and MCSE reported.
   Unchanged fallback pairs must agree to parity tolerance and contribute exactly
   zero. Keep negative moves. Neither missing nor refused draws contribute zero.
   Show separate results on jointly supported pairs, requiring supplied inference
   and no sparse label in either version. `evidence/schema.py:54-84` can return
   plugin numbers regardless of status, unlike `sparse_arm_support.py:1707-1711`.
   Label an empty supported subset explicitly and make no supported claim from
   that subset. Do not substitute this subset for the inherited numeric reading.

A failure anywhere returns that family to statistical redesign and fresh review
before a default change. For a favorable planning alternative suppose primary and
bridge readings complete, no infrastructure or parity failures, other numeric
pairs available with probability .99, and valid target changes with unconditional
probability .70. Per target the binomial lower tails below 144 valid and 80
changed are bounded respectively by exp[−160 KL(.90||.99)] and exp[−160 KL(.50||.70)],
where KL is Bernoulli relative entropy. At a positive mean .010 and SD .030 among
valid pairs including zeros, a normal planning approximation at 144 gives probability
of wrong sign Φ(−4)≈.000032. With no independence assumed across targets, the sum
of those three miss estimates over 12 targets is below .0005. The two mechanism
tests still dominate. In design review compute the actual noncentral-t and binomial
tails, show the joint bound with the screens and sensitivity to larger dispersion
and lower paired availability. The transferred-H audit is a check on implementation
and interpretation, not another direction test for advancement. Resolve any failed
audit before relying on the diagnostic. Keep selection unresolved without both
selection checks. No reanalysis to choose an alternative k.

Record estimate, SE and coverage on the same scale as each registration, including the
study's ratio and interval transformations. For underlying TMLE record pre-leverage variance,
reported SE, factor, df, quantile, interval endpoints, calibration shift and max weight,
counts, inference status and refusal transitions. For OVB record those on the base fit and
the full bound-curve variance separately. Reconcile log SE changes into log pre-factor SE
and log multiplier where multiplicative, then show the separate critical-value change.
Do not infer a t quantile from a transformed half-width. Assert unchanged targeted means,
bound centers, sampling tilt and first-pass curve where applicable, to 1e-10 absolute plus
1e-9 relative. A missing pair counts as missing, never zero movement. Report denominators
and the all-version intersection separately from paired counts. No silent replacement.

Deterministic controls have power one against their stated mutations. With s=.5 and equal
weights, two equal blocks of 200 rows with 80 and 120 carriers have T=.8 and 1.2, and after
pooling T=1. With p=q=.5, the bridge must remove both deviations. With p=q=.4 and .6
respectively the bridge must retain both. With q=.45 and .55 the assignment and composition
pieces split equally around p=.5. Check the block formulas independently of PAVA, and
add a nonuniform-weight permutation and a reversed carrier witness. Force a wrong mask, a
unit-weight replacement, a variant that moves the first pass and a variant using a natural
RR SE where log is required. Force a change in an unrelated arm alone, relabel
identical levels, switch all fits to fallback, omit a refusal row, remove enough
pairs to leave 143, use unrestricted 160 in place of Guarded, and bypass the
support veto on the two-group counterexample in plan §4. The harness must reject
each mutation. Pin 79 versus 80 changes and a zero mean on otherwise complete
pairs. A smoke pass includes all
routes, independent untouched-20 parity and metadata round-trip.

Plan for at most 6,240 full-fit equivalents before reuse (160 × seven fits × five settings
plus 640 bridge fits), plus smoke. At 1 core-second per fit this is 1.74 core-hours before
extra bound evaluations. Reserve 4 core-hours, reforecast from the reviewed smoke and
check the shared allowance before continuing. Use only the parent-approved VM and runner
procedure in plan §8. Write immutable numbered checkpoints by design and draw with hashes
of source, settings, seed and version, and reject repeated or missing keys on merge.
Report failures and any contrary result to the row. If either statistical test misses,
revisit the mechanism in a reviewed revision. Passing allows development only.
