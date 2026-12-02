# X130 Part B plan review B2 (rev B2)

**Verdict: amend then implement.** No blocking findings remain. Rev B2 fixes both blocking
findings of review B1 and every one of its majors in substance, and I re-checked each against
the code and the pilot data. Two new major findings remain:

- **M1.** Rev B2 added a guard on the ratio's second moment, the tail-share warning, and it
  almost never fires on the plan's own example (`Scale(1.5)`), while the balance test
  over-rejects that true ratio.
- **M2.** The ladder pilot's Q-ok was a stand-in fitted with the true polynomial outcome. The
  declared Q-ok, a Super Learner, reads a higher `rho`. G5 and G6 compare Q-ins against that
  declared Q-ok, so their pass probability is not yet established.

There are also three new minors. One of them (m1) is my own error in review B1: m7 asked Rev B2 to cover a declared dose
mechanism, and the library refuses a declared mechanism on a continuous dose. Once M1 and the
minors are fixed, implementation can start without another full review. The M1 fix needs a
check, and M2's pilot result should be recorded in the declaration.

On the ladder: I accept the thread's change from the 0.80 floor to separation rules with the
power printed. The pre-study run **is needed** before the declaration, but in a changed form. It
must use the declared Super Learner Q-ok, and Q-ok-C, not the polynomial stand-in. Its Q-ins half
is no longer needed. I ran the first 11 Super Learner data sets myself (M2 and the last section);
about 3 to 4 CPU-h more settles it.

Reviewer: Opus plan review, 2026-12-02.

Counts: **0 blocking, 2 major, 3 minor, 2 nits.**

## What I read and ran

- I read `plan-B.md` rev B2 (`3218bc6`) in full, the remediation table appended to
  `plan-review-B1.md`, the `sources.md` entry [L11], and `b-pilot/`: `ladderpilot.py`,
  `ladder_results.jsonl`, `balt.txt` and the balance scripts.
- I checked these against cleverly-tmle `d502d02d`:
  - `MixedDensity.mass_between`, `density.py:1385-1388`;
  - `RESTRICTION_TEMPLATE`, `treatment_covariates.py:39`;
  - `joint_density.py:1710`;
  - `test_plotting_result_matrix.py:427`, `:663`;
  - `known_mechanism.py:129-135`;
  - the continuous-dose branch of `_nuisance.py:2765-2812`.
- I recomputed the binomial pass probabilities of G3, G5, G6, G8, G9 and C6, by exact binomial
  and by 40,000 simulated binomial pairs.
- New probes are in `/tmp/claude-0/b-review/b2/`, about 38 CPU-minutes in all:
  - `scale.py`: the `Scale(1.5)` level;
  - inline checks of the tail-share and Hill readings;
  - `lp.py`: the pilot's ladder script with the declared Super Learner Q-ok added (pipeline
    `oksl`, `oksl` rows in `sl_*.jsonl`, 11 data sets with the timing run), plus 40 more Q-ins data
    sets (`ins_*.jsonl`).

## Review B1's findings

| finding | rev B2 | fixed in substance |
| --- | --- | --- |
| B1 | The coverage regressors and `H` are built on `data.covariate_names` plus the other treatment components, whatever `treatment_covariates=` declares (2.2.2, 2.3). The reduced-ratio analogue of Thm. 1 is derived. C2 and C4 are gated to fail. The witnesses are T6(c), run through `learners()`, and T7(c). Q-ratio-mis is built with `treatment_covariates`. | yes |
| B2 | The default `H` is bounded (`tanh`). The family rule is Bonferroni on `t` with `k - 1` degrees of freedom. The pilot measured levels of 0.0415, 0.041 and 0.045, consistent with my bounded-`z` probe (0.047). The multiplier bootstraps were measured and rejected on evidence. The moment condition is stated. | the level, yes. The guard on the moment condition does not work (M1 below) |
| M1 | F3 is withdrawn, and the route is stated as an invariant tested in T2. The swap case is decided: the alternative runs on the fit's route, and its reading names each declaration the route does not read. A dose MSM has no route. | yes. T2's mutation (setting `ratio = None` on the copy) can now fail |
| M2 | The moments read `component_rows`, with the `1`-moment arithmetic stated. T7(e) has an all-rows mutation. | yes |
| M3 | A dose ladder pilot ran: 20 data sets per pipeline at the top rung. The rules became separation rules with the power printed, at 200 data sets each. | yes. I accept separation in place of the floor (below) |
| M4 | Every gate and gated-to-fail control is listed with its probability. | yes. C6 is 0.993, not 0.989 (N1) |
| m1 | Tie-broken p-value. The `+1` form is marked as the plan's derivation. | yes |
| m2 | The mixed-density CDF adds the atom masses. A vector factor with atoms is refused (R-B10). T6(d) runs on a real `MixedDensity` with two mutations. | yes |
| m3 | Bernoulli thinning on one global kept set. `units` goes through `_qualified`. T4 covers the mixed density and a screened learner. | yes. An empty kept set is not handled (new m3) |
| m4 | R-B9 goes through `_refit_configuration_refusal`. | yes |
| m5 | The categorical components are in `H` and in the basis. T5 asserts the columns agree. | yes. Which value of those components is read on the right side is not stated (new m2) |
| m6 | The reading names the bounded and the unbounded ratio. | yes |
| m7 | A declared dose mechanism is covered. | **no, and my B1 finding was wrong:** that structure does not exist (new m1) |
| m8 | Witnesses for the cell slopes, drift's movement entries, the weighted identity, and T6(c)'s coefficient. | yes |
| m9 | R-B6's 100 is stated as a declared power floor. | yes |
| N1 to N5 | All five adopted. | yes |

## Major

### M1. The tail-share warning does not detect the case it was added for, and the balance test over-rejects there

Location: 2.3 "Moment condition" (`BALANCE_TAIL_SHARE = 0.05`), T7(h).

**Evidence.**

- With `E[r^2] = infinity`, the largest share of `sum r_hat` held by one row still shrinks as `n`
  grows; it just shrinks slowly. Under `Scale(1.5)` on a standard normal dose,
  `r = exp(0.278 a^2) / 1.5` and its tail index is about 1.8, on 2,000 draws per `n`:

  | `n` | median top-row share | P(share > 0.05) |
  | --- | --- | --- |
  | 250 | 0.033 | 0.27 |
  | 1000 | 0.0165 | 0.069 |
  | 5000 | 0.0077 | 0.016 |

  So at study-sized `n` the warning stays silent in more than 9 of 10 fits that violate the
  condition. T7(h), "the tail-share warning on `Scale(1.5)`", fails, or passes only on a chosen
  seed.
- The violation is not harmless for the check. Probe `scale.py`: the true `Scale(1.5)` ratio
  (dose `N(0.5 W1, 1)`, three covariates), rev B2's bounded `H` and Bonferroni-`t`, `n = 1000`,
  2,000 data sets. The family rejection rate is **0.086**. A user would see a correct ratio
  flagged and, most of the time, no warning.
- A reading that does track the tail exists. The Hill estimate of the tail index of `r_hat`,
  computed on its top `sqrt(n)` values, at `n = 1000` with 2,000 draws:

  | ratio | median Hill estimate | P(estimate < 2.5) |
  | --- | --- | --- |
  | `Scale(1.5)` | 2.05 | 0.84 |
  | D1's shift ratio (lognormal) | 5.2 | 0.000 |

**Fix.**

1. Replace the top-row share with a tail-index reading. One option is the Hill estimate on the
   top `ceil(sqrt(k))` values of `r_hat`, warning below a declared constant (for example 2.5).
   Declare the estimator and the threshold.
2. Measure the warning's two rates in the design test before the declaration: its firing rate on
   `Scale(1.5)` and its false-warning rate on D1's shift ratio, at `n = 250` and `n = 1000`.
3. Give T7(h) a fixed `n` and seed set, and assert a firing rate taken from that measurement.
4. When the warning fires, the balance reading says that a flag may come from the ratio's tail
   rather than from a wrong ratio. Print the `Scale(1.5)` level (about 0.086) in
   `validation-methods.md` as the measured cost of violating the condition.
5. Keep "no test can confirm a moment" in the docs. The warning is a reading, never a verdict.

### M2. G5's and G6's pass probability rests on Q-ok's ladder rate, and the pilot measured a stand-in, not the declared Q-ok

Location: 5.3 "Ladder rules after the pilot", 5.5's ladder table, and the family table's G5 and G6
rows.

**Evidence.**

- The pilot's Q-ok and Q-ok-C were stand-ins with the true degree-2 polynomial outcome (5.5). The
  declared Q-ok is a Super Learner: degree-2 GLM plus extra trees (40 trees, leaf 10), with 3
  inner folds, as in Part A's `_p_ok` (`tests/studies/_learner_assessment_laws.py:219-233`),
  cross-fitted.
- I ran that Super Learner Q-ok through the pilot's own script on D1: top rung 0.7, 120 refits,
  11 data sets, seeds 300 to 310.
  - It rejected with `rho > 1` in **2 of 11** data sets (CP 95% interval 0.02 to 0.52), with
    median `rho` 1.03 and mean `log rho` +0.016.
  - The stand-in read 0 of 20, median 0.951 and mean `log rho` -0.057.
  - So the declared Q-ok's SE runs slightly short of the ladder's reference. Part A's P-ok, with
    the same library, rejected 0.40 at this rung.
- In the same run, 40 more Q-ins data sets (seeds 200 to 239) rejected 24 times. Pooled with the
  pilot that is 33 of 60 (0.55, CP 0.42 to 0.68).
- Pass probability of G5 at 200 data sets each (40,000 simulated pairs):

  | Q-ins rate | Q-ok 0.15 | Q-ok 0.18 | Q-ok 0.20 | Q-ok 0.25 | Q-ok 0.30 |
  | --- | --- | --- | --- | --- | --- |
  | 0.42 | 0.999 | 0.993 | 0.975 | 0.771 | 0.357 |
  | 0.48 | 1.000 | 1.000 | 0.999 | 0.976 | 0.800 |
  | 0.55 | 1.000 | 1.000 | 1.000 | 1.000 | 0.987 |

  The predictive pass probability over Jeffreys posteriors from 33 of 60 and 2 of 10 is about
  0.92. Rev B2 states "about 1.000", with a 0.847 corner. That figure assumed Q-ok at the nominal
  0.025, or at the stand-in's 0.089 upper bound.
- G6 compares Q-ins-C with Q-ok-C, which is also "Q-ok's" Super Learner outcome on D1-C, so the
  same gap applies. G9's Q-ok-M is the declared in-sample polynomial GLM, so its pilot is the real
  pipeline.

**Fix.**

1. Before the declaration, run the declared Super Learner Q-ok and Q-ok-C at the top rung, about
   40 data sets each. That is about 1.5 and 2.5 CPU-h at the 139 s and about 200 s per data set I
   measured or estimate.
2. Recompute G5's and G6's pass probability in the design test from those rates and from Q-ins's
   pooled 33 of 60.
3. Declare now what happens if the declared Q-ok's rate turns out above about 0.25, where G5
   drops below 0.8. The honest options:
   - keep the separation rule and accept the lower pass probability, stated;
   - or print the ladder cell only.

   Do not swap Q-ok's learner after the pilot.
4. Replace 5.5's sentence "No further pilot is needed for the ladder rules" with the result.
5. The docs' wording should say that a valid adaptive pipeline can also read `rho > 1` at this
   rate.

## Minor

### m1. A declared dose mechanism does not exist, so rev B2's rows and tests for it must go (my B1 m7 was wrong)

**Evidence.**

- `CausalData` refuses `treatment_probabilities=` on a continuous treatment with
  `CONTINUOUS_REFUSAL` (`data/known_mechanism.py:129-135`, `IMPLEMENTATION_GAP`, X63): "A known
  density is not supported."
- My probe at `d502d02d`: `CausalData.from_frame(..., treatment_kind="continuous",
  treatment_probabilities=...)` raises that `CapabilityError`.
- The continuous branch of `_nuisance.py` (`:2765-2812`) always fits the density.
- The line I cited in review B1 (`tmle.py:3565`) is the route rule's branch for declarations that
  exist, which are arm-coded. It is never reached on a dose.

**Fix.** Remove from rev B2:

- the "declared dose mechanism" entries in the route table of 1.1, in the table of 1.2 and in
  the table of 1.3;
- the last sentence of R-B3;
- drift's "a declared density is not refitted";
- the declared-density cases in T1 and T6(e).

The known-density case belongs to X63, and Part B can say that in one line.

### m2. On a vector fit, say that the treatment-component columns of `H` are read at `d_c` on the right side

**Evidence.** Rev B2 builds `X~` from "the full adjustment set plus every other treatment
component". The identity's right side is `h(d_c(A, W), W)`, so for a joint policy that moves a
categorical (or a second continuous) component, those columns must be evaluated at the component
values `d_c` assigns (`PolicySet.shifted` is `(n, C, d)` on a vector). A natural implementation
standardizes `X~` once from the observed data, like a covariate, and reads it unchanged on both
sides. That gives `r h(F) - h(F)`, a moment that cannot detect an error in the categorical
factor's part of the ratio.

**Fix.**

1. State in 2.3 that every treatment-component column is evaluated at `d_c`'s values on the right
   side, using the observed data's standardization constants.
2. Add a T7 witness: a vector policy that moves `F` only, on an exact law. The true ratio passes.
   A mutation that reads the observed `F` on the right side fails the `F` moments.

### m3. Bernoulli thinning can keep no unit, or no row of one class

**Evidence.** Part A's draws keep at least one row or group (`max(1, ceil(share * m))`,
`_training_share.py:80`, `:90`, `:96`). The rule `keys[u] < share` keeps no unit with probability
`(1 - share)^m`. That is small for a whole fold, but an atom fit or a hazard fit with only a few
atom units, or a clustered factor with few clusters, can end up with no unit or a single class.
The wrapped learner then raises, or fits a constant.

**Fix.** Declare the behaviour:

1. If the kept set restricted to a fit's units is empty, or holds one class of a classification
   target, keep the unit with the smallest key (and one of the missing class), and record it.
2. Or report that share refit as failed, with a reason the drift reading prints.

T4 gets a case with very few atom units.

## Nits

- **N1.** C6's probability at a rate of 0.091 is 0.993 (`P(X > 69)`, `Bin(1000, 0.091)`), not
  0.989. Under the tie-broken rule, T6(b)'s p-value is not uniform on `[0, 1]`: it satisfies
  `P(p <= k/200) = k/200`. State the claim that way. The KS check passes either way.
- **N2.** G4's measurement (200 of 200 against 3 of 400) re-implemented the classifier ratio on
  stacked logistic fits. Review B1's library-route probe (40 of 40 against 0 of 40) supports the
  same conclusion; cite both.

## The ladder rules and the G5 pre-study run

**Separation rather than the 0.80 floor: accepted.**

- Part A already decided that the ladder gives no verdict (`plan.md` rev 11). Its gated rule's
  job is to show that the tool tells an SE-short pipeline from a correct one, at a declared size.
- A Clopper-Pearson-disjoint rule at 200 data sets per pipeline does that. The measured power is
  printed and quoted, and the docs do not claim reliable detection.
- `guide/studies.md` asks for the power to be computed and reached before the declaration. The
  pilot and the pass-probability table do that, and the separation threshold is declared before
  any run.
- I reproduced the pass probabilities: 0.845 at (0.23, 0.089) and 1.000 at the point rates.

**The pre-study run is needed, in a changed form.** The 0.85 corner sets Q-ins and the Q-ok
pipeline at opposite 95% ends at once, which overstates the risk on the Q-ins side. The real open
question was whether the declared Super Learner Q-ok has a higher `rho > 1` rate than the
stand-in. I ran both quantities (about 38 CPU-minutes, `/tmp/claude-0/b-review/b2/`):

| pipeline | data sets | `rho > 1` rejections | `rho < 1` rejections | median `rho` | mean `log rho` | s per data set |
| --- | --- | --- | --- | --- | --- | --- |
| Q-ins (more seeds, 200 to 239) | 40 | 24 | 0 | 1.143 | 0.130 | 33.5 |
| Q-ins, pooled with the pilot | 60 | 33 (CP 0.42 to 0.68) | 0 | | | |
| Q-ok, declared Super Learner (seeds 300 to 310) | 11 | 2 (CP 0.02 to 0.52) | 0 | 1.03 | 0.016 | 101 to 139 |
| Q-ok stand-in, pilot | 20 | 0 | 3 | 0.951 | -0.057 | 22 |

- The Q-ins side is settled. 0.55 is well clear of what the separation rule needs, and more
  Q-ins seeds would add nothing.
- The Q-ok side is not settled. The declared Super Learner sits higher than the stand-in, and 11
  data sets leave its rate anywhere from 0.02 to 0.52. Since G5 falls to 0.77 at a Q-ok rate of
  0.25 with Q-ins at 0.42, that run decides whether G5 is a 0.99 gate or a 0.8 gate.
- So: run it, on the declared Super Learner Q-ok and Q-ok-C (M2), about 4 CPU-h, before the
  declaration. It is cheap next to the 64 CPU-h study, and it is the only input to G5's and G6's
  stated probabilities that is still a guess. My 11 data sets can count toward it if the
  declaration records seeds 300 to 310.

## Checked and holds

- **Remediation claims checked against the code.**
  - `mass_between` excludes the atoms (`density.py:1385-1388`).
  - The vector factor with atoms is fitted on the continuous rows only (`joint_density.py:1710`).
  - `RESTRICTION_TEMPLATE` is at `treatment_covariates.py:39`.
  - The plotting-matrix case `point_tmle_two_phase` is at `test_plotting_result_matrix.py:427`
    and `:663`.
  - The `_refit_configuration_refusal` chain is at `tmle.py:5049-5088`.
- **Probabilities.**
  - G3: P(at most 69) at 0.0415 is 1.000.
  - G8: 0.9998 at 0.045, and 0.992 at 0.052. The 95% CI of 180 of 4,000 is 0.039 to 0.052.
  - G5, G6, G9: at the point rates about 1.000; at the corner, G5 0.845.
- **Budget.** The declared Super Learner Q-ok ladder took 101 to 139 s per data set (fit plus
  120 refits at the 0.7 rung, the higher figure with 4 jobs sharing the machine), about 0.8 to
  1.2 s per refit. That is within the plan's 2 s per fit, so the 64 CPU-h total stands, if
  anything high.
- **The `sources.md` entry [L11]** is present, and matches the read recorded in review B1.

## Remediation (rev B3, 2026-12-02)

Every finding is adopted; none is rebutted. Section numbers are `plan-B.md` rev B3's.

| finding | change | where |
| --- | --- | --- |
| M1 | The top-row share is withdrawn. A declared Hill tail-index reading replaces it: `q = ceil(sqrt(k))` order statistics of `r_hat` (cluster sums on a clustered fit, `component_rows` on a fold-average one), warning below `BALANCE_TAIL_INDEX = 2.5`. The warning text says a flag may come from the tail. Rates measured on the true ratios (`b-pilot/tail/`): `Scale(1.5)` 0.76 at `n = 250` and 0.88 at `n = 1000`, D1 0.0003 and 0.0000. Also `Scale(1.3)` (finite second moment, tail index 2.45) 0.34, where the balance level is already 0.067 to 0.071. `Scale(1.5)`'s balance level is 0.130 at `n = 250` and 0.094 at `n = 1000` (your 0.086), printed in `validation-methods.md`. The design test recomputes the rates. T7(h): at least 150 of 200 on `Scale(1.5)`, at most 2 of 200 on D1, at `n = 1000` on fixed seeds, with the top-row share as a mutation. "No test can confirm a moment" stays. | 2.3 "Moment condition", T7(h) |
| M2 | The pre-study ran 40 data sets each of the declared Super Learner Q-ok (D1, seeds 400-439) and Q-ok-C (D1-C, seeds 400-439) at the top rung with 120 refits. Q-ok pools your 10 recorded data sets (seeds 301-310; seed 300 was not recorded, and no seed collides), recorded in the declaration text. Cost: 3.1 CPU-h, in `b-pilot/prestudy/`, checkpointed per data set. The rule for a high Q-ok rate was declared before any result was read: each of G5 and G6 stays gated if its predictive pass probability (Jeffreys posteriors, 200 data sets each) is at least 0.90, which with Q-ins at 33/60 is crossed near a Q-ok rate of 0.28. Otherwise that rule is printed, and Q-ok's learner is not changed either way. Results: Q-ok 2/50 (CP 0.005-0.14, median rho 0.963), Q-ok-C 1/40 (0.001-0.13). Q-ins-C was widened with 20 more seeds to 18/40. G5 0.9999 corner, 1.000 predictive; G6 0.864 corner, 0.999 predictive. Both stay gated. The family product is about 0.979 (about 0.81 at all corners). 5.5's 'no further pilot' sentence is replaced by the pre-study table. The docs say a valid adaptive pipeline can read rho > 1 at Q-ok's measured rate. | 5.3 "Ladder rules after the pilot", family table, 5.5 |
| m1 | All declared-dose-mechanism content is removed: the route-table cell (1.1), the 1.2 row, the 1.3 row, the 1.3 "unless declared", R-B3's last sentence, drift's "not refitted", the T1 kind, and T6(e). One line in 1.2 cites `known_mechanism.py:129-135` and assigns the case to X63. | 1.1, 1.2, 1.3, 1.4 (R-B3), 2.1 refit table, T1, T6(e) |
| m2 | 2.3 states that each treatment-component column of `X~` is read at `d_c`'s value on the right side, with the observed standardization constants. Only covariate columns are shared. New witness T7(i): a vector policy that moves a binary `F` only; the true ratio passes, and reading the observed `F` on the right side fails. | 2.3 "Default functions", T7(i) |
| m3 | Declared padding: an empty kept set keeps the fit's unit with the smallest key, and a one-class binary target adds the smallest-key unit of the missing class. Padding is deterministic, recorded in `padded_units`, and counted in drift's reading. Failing the share fit was the alternative, and the reason it was not chosen is stated. T4 adds a 3-of-200 atom-unit case, with a mutation that raises. | 2.1 (F1), T4 |
| N1 | C6 is 0.993 in 5.3 and the family table. T6(b) states `P(p <= k/200) = k/200` and runs KS against the grid. | 5.3, T6(b) |
| N2 | G4 cites both the stacked-logistic measurement and review B1's library-route probe (40 of 40 against 0 of 40). | 5.3 (G4), family table |
