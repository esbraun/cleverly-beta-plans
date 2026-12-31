# X412 plan: check an interval on data simulated from the user's own fit

Rev 4, 2026-12-31

Row: [scope.md](scope.md). Rule it serves: [cautions](../../guide/cautions.md). Code is cited at cleverly-tmle `83bee4ba`.
Paths without a folder are under `src/cleverly/`. Statistical row. No library code exists yet.
Challenge: [round one](independent-plan-review.md), [round two](independent-plan-review-2.md), [the check of both](independent-plan-review-check.md).

**In short.** `result.check_interval()` builds a population from the user's own fit, draws 400 samples from it, runs the same
analysis on each and counts how often the interval holds the known truth. It does the same in four more populations, in which the
people least likely to get a treatment have a higher or lower risk than fitted: moved to a limit computed from their own data, or half as far. It
prints up to five rows. It never says "pass". The first version covers yes/no outcomes only.

## 0. Sources

| source | read | what it gives |
| --- | --- | --- |
| Petersen, Porter, Gruber, Wang & van der Laan (2012), *Stat Methods Med Res* 21(1):31-54 | sections 4 to 5.1, author manuscript PMC4107929, through a page reader that returned short quotes and paraphrase, on 2026-12-31. The same section in the working-paper PDF (2.4.1, pp. 19-22) | the "as fitted" population: resample the covariates, draw treatment from the fitted `g_n`, draw the outcome from the fitted outcome model, truth is the G-computation value of the original sample. The authors call its answer "optimistic" and say why: it leaves out a wrong model |
| Franklin, Schneeweiss, Polinski & Rassen (2014), *CSDA* 72:219-226 | not read here; `docs/references.md` records a first-hand reading | the design of the shipped `plasmode` |
| Clopper & Pearson (1934) limits for a proportion | standard; no page is cited for it. The implementer adds a locator to `docs/references.md` only after reading one | the limits of a risk in a group fixed in advance |

The four extra populations are this row's own construction. No source is claimed for them. They need none: each is a fully
specified population with a computed truth, and the output states what was assumed. The choice of the group is a rule for picking a
scenario and carries no coverage claim. Because the group is chosen from the data, its limits are not confidence limits either. The fitted risk of a group, and
the risk halfway, can lie outside its limits. So the rows are scenarios, and no text says that the data allow each of them or rule out others.

## 1. Scope

**Ships.** `check_interval()` on a one-visit fit with independent rows and a **yes/no outcome**:

- methods: `TMLE` (in-sample, cross-fitted, fold-evaluated, repeated splits) and `DRTMLE`;
- a treatment with two or more arms, estimated or declared treatment probabilities;
- arm means, differences, ATT and ATC, risk ratios and odds ratios.

**Refused**, before any refit. Every text ends with the same way out: "Write a simulation of data like yours and run
`CoverageStudy` (user guide, Inference, 'Run a coverage study of your own setup')."

| fit | code | condition printed |
| --- | --- | --- |
| an outcome that is not yes/no | `implementation_gap`, X82 | the check moves the risk of a few people to a limit computed from their data. For a cost or a score there is no such limit |
| an estimate within a stratum, or a fit with `strata=` | `implementation_gap`, X82 | the check does not yet choose its group inside a stratum |
| clusters | `implementation_gap`, X82 | the check draws independent rows. Rows in a cluster depend on each other, and the fit has no model of that dependence |
| a declared weights column, also one of equal weights; replicate weights; two-phase and case-control samples | `implementation_gap`, X82 | the check has no model of how the weights or the sample arise |
| a missing outcome or treatment, or an intermediate variable | `implementation_gap`, X82 | the check does not yet draw which values are missing (or the intermediate) |
| several visits, survival, mediation, a dose, a policy, a tilt, a learned rule, a working model, natural-course estimates, external data, Riesz fits, an exposure ranking | `implementation_gap`, X82 | the check covers means and comparisons of treatment groups at one visit. This is an estimate of `<kind>` |
| fitted chances of three or more arms that do not add to one | `implementation_gap`, X82 | the fitted chances of the treatments do not add to one, so no treatment can be drawn from them |
| collaborative TMLE | `implementation_gap`, X82 | its treatment model is chosen for the estimate and does not describe how treatment was given |
| `AdaptiveIPTW` | `implementation_gap`, X82 | the fit has no outcome model to simulate from |
| a ratio whose value in the fitted population does not exist: a fitted risk of 0, or of 1 for an odds ratio | `invalid_declaration` | the outcome model gives everyone in one treatment group a risk of 0 (or 1), so the simulated data have no ratio to compare with |
| ATT or ATC with fitted chances of the conditioning treatment that add to 0 | `invalid_declaration` | the treatment model gives everyone a chance of 0 of being in the group this estimate is about, so the simulated data have no such group |
| the estimate shows no interval | `invalid_declaration` | there is no interval to check: `<the status's own reason>` |
| a fit with `split_plan=`, or a refit with `frozen_folds=` or `frozen_seeds=` | `invalid_declaration` | the folds are fixed to the rows of the data, and the check draws new rows. Refit without them |
| a result without its estimator | `invalid_declaration` | the result does not hold the settings needed to refit |

**Why so narrow.** For a yes/no outcome everything the check needs exists: a mean fixes the whole distribution, 0 and 1 are true
ends, and a group with no follower still has limits. For any other outcome none of the three holds. The challenge showed populations
that cannot exist, and a t interval of [0, 0] from two zero costs. "As fitted" alone would run for a cost, but it shows none of the
known failing laws and misread the one skewed law tried. Strata go because the group rule would need its own evidence there, and because a
stratum with one treated person stops cross-fitted DR-TMLE with an error the check cannot tell from a bug. All known
failing laws that this row was opened for have a yes/no outcome.

**Out of scope.** The bootstrap interval, bands and adjusted p-values (the check reads `.ci` alone and refits with
`n_bootstrap=0` and no band); any change to an estimate, standard error, interval, label or status.

## 2. Theory

**Population.** Let `W_1..W_n` be the sample's covariate rows, `g(a | W_i)` a treatment law and `m(a, W_i)` a risk. A
draw takes `n` rows from `W_1..W_n` with replacement, a treatment from `g` and a yes/no outcome with risk `m`. The rows are independent and
identically distributed, and every truth is a finite sum:

- `ey[a] = (1/n) sum_i m(a, W_i)`; difference, risk ratio and odds ratio follow from the two sums;
- `att = sum_i g(v | W_i) {m(v, W_i) - m(r, W_i)} / sum_i g(v | W_i)`, and `atc` with `g(r | W_i)`.

`PointTarget.truth` (`validation/_point_generated.py:489`) has these sums and is reused, with the weights 1, `g(v | W)` or `g(r | W)` passed
in. The truth reads `m` and `g` only, never a refit.

**Treatment law.** The declared probabilities when the fit has them, else the fit's own predictions *before* any limit
(`nuisance.propensity.values`, `estimators/_nuisance.py:222`, documented there as untruncated). So the bias that a limit causes is in
the check. With `repeats=R` the first split's predictions are used, here and for the outcome.

**Risk "as fitted".** The initial outcome predictions `nuisance.outcome.arms`. The scope says "with the fitted effect". The effect in this
population is the plug-in value of the outcome model, as in Petersen et al., and not the TMLE estimate. The targeted predictions would match
the estimate, but they differ for each estimand, and with small propensities they carry the noise of the correction. The output prints the
truth of each population, so nothing is hidden.

**People with the same covariates get the same `g` and `m`.** With cross-fitting two people with equal covariates can have different
predictions, because they sit in different folds. Drawn that way, the fold acts as a confounder that no refit sees: with
(g, m) = (.2, .2) for one half and (.8, .8) for the other, the average risk is .50 and the risk among the treated is .68. So both predictions are
averaged over the people who share all covariates, before anything else. With a continuous covariate this changes nothing. Declared probabilities are kept as
they are, and "same covariates" then includes "same declared probabilities". After this step `g` and `m` are functions of what the refit reads,
so there is no missing confounder in any of the five populations.

**The group of an arm.** Each arm that the estimate compares gets one group (one arm for a mean, two for a comparison). For arm `a`:

1. Sort the people by `g(a | W)`. The candidates are all sets "the people with `g(a | W)` at most `c`", up to everyone. People with
   exactly equal chances are never split.
2. For a candidate `S`, take the followers seen in it (`A = a`) and their Clopper-Pearson 95% limits `L, U`. With no follower they are 0 and 1.
3. Let `now` be the risk in `S` as fitted, weighted by `g(a | W)`, because that is what followers show. (If every `g` in `S` is 0, the plain mean.)
   To bring it to `U`, every risk in `S` moves the same share of its distance to 1: `m' = m + u (1 - m)`, `u = (U - now) / (1 - now)`. To bring
   it to `L`: `m' = m (1 - d)`, `d = (now - L) / now`. A limit that does not lie beyond `now` gives no move. `m'` stays in `[0, 1]`.
4. Score = the larger change that the two moves make in the arm's risk (with the weights of the truth), divided by `sqrt(1 + r)`, where `r` is the number of
   followers with the rarer outcome expected in `S` as fitted. The divisor is there because a group with many followers reveals its own risk,
   and the interval then allows for it.
5. Take the candidate with the highest score, the smaller set when two are equal.

Everything is a running sum over the sorted people, so all candidates cost one pass.

**Five populations.** They are ordered by the true value of the estimate: "lowest", "halfway lower", "as fitted", "halfway higher", "highest".

- For a mean, its group is at `L` or `U`.
- For a comparison both groups move at once, in opposite directions: treated group up and reference group down for "highest", the reverse for "lowest".
- "Halfway" uses half of each move.
- A row is left out, and the output says so, when no group can move that way or when a ratio has no value there. So five is the most, and 2,000 refits at 400 draws.

Halfway is needed because the limit is not always the worst place (section 2a).

**What it cannot show.** The output prints the first line and the third, the docs all of them.

- A wrong model for the other people, a missing confounder, dependence between rows, a gap in the theory of the method.
- Differences *inside* the chosen group: the check moves the whole group one way.
- A difference between the chosen group and everyone else that the outcome model leaves out. The others stay at their fitted risk, however different
  the risk seen among them. With an outcome model that knows only the treatment and a limit that binds for everyone, two laws with two covariate cells cover 0.67 and 0.76
  while every row reads above 0.90 (challenge, round two). Moving the others to their own observed rate shows both. That is a new rule with no evidence on ordinary data yet, so it is not built.
- A thin group that the treatment model does not see.
- A draw repeats people. With cross-fitting, a copy of a person can sit in the training folds, and a learner that remembers people then predicts
  better, or worse, than on new people.

**Linear-remainder check.** Not applicable. The row ships no estimator and no interval.

**Simulation error.** At 95% with 400 draws, 1.1 points. The output prints the 95% Clopper-Pearson range of each row, which is also right at 0 and at
400 of 400. All rows use the same random numbers.

## 2a. Early challenge

Prototype: [proto2.py](evidence/plan-2/proto2.py), run on the shipped `TMLE` through the fit's own stored data object. Each line is 12 data sets from
the law, each checked with 150 draws a row (simulation error 1.8 points; the lowest of five rows is therefore about 2 points too low).
Output: [run1.txt](evidence/plan-2/run1.txt), and [run3.txt](evidence/plan-2/run3.txt) for the opposite groups.

**1. Can it work at all?** Yes. The check shows the miss in 95 of 96 data sets of eight failing laws and in half of those of the weakest, while the "as fitted" row alone shows it on almost none of their data sets.
In nine ordinary fits no data set of 107 has a row under 90. That counts low coverage only. In the fit with 6% treated 506 draws were withheld, about 6%.

| law, estimate `ey1` unless named | the interval's true coverage | "as fitted" row under 90 | lowest row: 10%, median, 90% of data sets | data sets with a row under 90 |
| --- | ---: | ---: | --- | ---: |
| 8% of 1,200 people, chance 0.01, declared (the empty group) | 0.60 | 0 | 55, 59, 63 | 12 of 12 |
| 4% of 6,000, chance 0.01, limit 0.05, risk 0.65 | 0.38 | 0 | 1, 9, 51 | 12 of 12 |
| the same, risk 0.35 | 0.76 | 0 | 1, 9, 51 | 12 of 12 |
| 2.1% of 4,000, chance 0.015 | 0.71 | 0 | 68, 70, 73 | 12 of 12 |
| 0.4% of 6,000, chance 0.003, limit 0.05 | 0.77 | 0 | 67, 75, 88 | 11 of 12 |
| 1% of 4,000, chance 0.02 | 0.81 | 0 | 79, 84, 88 | 12 of 12 |
| errors that cancel (challenge, finding 5) | 0.61 | 1 | 82, 86, 87 | 12 of 12 |
| 5% of 2,000, chance 0.03 | 0.84 | 0 | 87, 89, 91 | 6 of 12 |
| opposite groups, ATE, 10,000 rows (challenge, finding 8) | 0.68 | 0 | 79, 82, 85 | 12 of 12 |
| good overlap, 200 rows | 0.97 | 0 | 93, 95, 97 | 0 |
| good overlap, 1,000 rows: `ey1`; ATE; ATT | 0.97 to 0.98 | 0; 0; 0 | medians 94, 95, 95 | 0; 0; 0 |
| the same: risk ratio; odds ratio; ATE with ten folds | 0.95 (risk ratio) | 0; 0; 0 | medians 95, 95, 95 | 0; 0; 0 |
| fair overlap, 1,000 rows | 0.98 | 0 | 93, 94, 96 | 0 |
| 6% treated, about 4 events among them, ATE | 0.97 | 0 | 94, 95, 96 | 0 of 11 |
| poor overlap, 1,000 rows: `ey1`; ATE | 0.97; 0.99 | 0; 0 | medians 94, 96 | 2 of 12; 0 |
| a sound interval, with a group of one expected follower (challenge, finding 11) | 0.94 | 0 | 48, 54, 59 | 12 of 12 |

True coverage is exact for the two laws of findings 5 and 11, and otherwise from 200 to 600 data sets (error 0.005 to 0.026). It was not measured for the odds ratio and the ten folds.
DR-TMLE, three arms with a risk ratio, and a declared 1:1 design with three repeats also ran, one data set each with 25 or 40 draws, without a failed refit ([run](evidence/plan-2/routes.txt)).

The last line is not a mistake of the check. Its interval is sound because the group has the same risk as everyone else. The row says what would happen if it had another.

**Is the table itself right?** On one data set the coverage of each population is known exactly, by binomial sums
(the challenge's `exact.py`). The prototype against it, with 4,000 draws a row ([run](evidence/plan-2/exact_rows.txt)):

| population | exact | prototype | difference in simulation errors |
| --- | ---: | ---: | ---: |
| as fitted | 93.44 | 93.77 | +0.9 |
| halfway higher | 91.57 | 92.12 | +1.3 |
| highest | 84.99 | 84.72 | -0.5 |

There are three rows, because the people seen in this group have a higher risk than fitted even at their lower limit.

**Rules that were tried and failed**

| rule | result |
| --- | --- |
| choose the group by the largest move alone (no divisor) | misses the two smallest groups: 6% of data sets show a row under 90 where the interval covers 0.77 and 0.81. It picks "everyone", whose outcome the sample reveals ([run](evidence/plan/run1-rule-largest-move.txt)) |
| the two limits without the halfway points | misses the group with three expected followers: 17% ([run](evidence/plan/run2-two-limits.txt)). The interval covers least when that group's risk is in the middle: 0.87 at a risk of 0.5, 0.92 at 0.9 ([sweep](evidence/plan/sweep.txt)) |
| only sets of 1, 2, 4, 8, ... expected followers (rev 1) | skips the set that matters in the law "errors that cancel": all rows read 93, the interval covers 0.61 (challenge, finding 5) |
| one arm at a time in a comparison (rev 1) | on the law "opposite groups" the lowest row stays near 93.7 in the limit, where the interval covers 0.73 (challenge, finding 8) |

**2. Which routes reach the code?**

| route | answer |
| --- | --- |
| folds drawn anew in each refit, fold-evaluated fits, repeats | covered; a refit runs the stored estimator (`TMLE.refit`, `estimators/tmle.py:4465`), test 12 |
| declared probabilities | covered, but not by itself: `with_treatment` drops the declaration (`data/causal_data.py:2441`), and the refit would then estimate the probabilities without a word. Each draw puts the declaration of the drawn rows back, as `PlasmodeLaw.draw` does. Test 3 asserts it on the refit |
| `conditional_form="known_score"` | covered: the ATT's population value is the same sum |
| three or more arms | covered; the other arms stay in the draw |
| `split_plan=`, frozen folds, strata, clusters, weights, missing values, intermediate | refused |
| loaded results | covered when the estimator is stored, otherwise refused |
| direct `TMLE(...).fit(...)` | returns a set, which forwards nothing: the call is `.single().check_interval()` |
| contrasts made afterwards with `result.contrast()` or `.ratio()` | not in `result.estimates`, so not reachable. A name that is unknown gets the list of names |
| a draw with an empty arm, or with one kind of outcome only | the refit fails (an empty arm raises `DataError`) or withholds; it is counted as that and never redrawn. The shipped plasmode redraws (`_point_generated.py:1081`), which hides these samples |
| an arm with 1 to 4 people | the refit raises `DataError`, withholds or shows an interval: TMLE showed one in 3 of 4 samples with two people ([run](evidence/plan-2/thin_errors.txt)). Each is counted as what it is |
| unconverged fits | the refit's own status decides: shown or withheld |
| a refit error that is not a numerical failure | stops the check (`recordable`, `validation/_failures.py:71`) |

**3. Which input would break the rule?** The hardest ones tried or known:

- A group with three expected followers: the weakest detection of the known laws. The interval there covers 0.84.
- Low- and high-risk people *inside* one group, or opposite groups whose risks also cancel within the arm. The check moves each group one way and sees part of it.
- A group the treatment model does not see. By construction nothing is shown.
- A sound interval with a group that has hardly any followers. With 4% of 20,000 people at a chance of 0.00125 and no difference between them and the others, the
  interval covers 0.94, and most data sets still show a low row. That is the answer to the question the row asks, and not a fault: the text under the table says so.
- A visible difference between the chosen group and the others (section 2, "What it cannot show"): all rows reassure at 0.67. Printed as a limit and reported in the screen.
- A flexible learner: an in-sample forest with leaves of 2 rows on 400 rows covers 0.92 and the "as fitted" row reads 87, because a population
  built from a forest is rougher than the smooth truth ([run](evidence/plan/forest.txt)).
- Few rows in a fold: a fold-evaluated fit with about 20 treated of 400 in ten folds covers 0.98 and the "as fitted" row reads 97 to 100 ([run](evidence/plan-2/thinfold.txt)).
  The failing laws of X391 and X406 have an outcome that is not yes/no, which this version refuses. Two yes/no laws with folds as thin cover 0.98 and 0.94, the second among the 264 of 400 fits that show an interval ([run](evidence/plan-2/thin_laws.txt)), so the
  screen has no such law.

**4. What ends the row?** The screen of section 5 misses a law that carries a criterion in B or C, and misses any of them again after the one repair of the group rule. There is one repair in all, not one a
law. Reported laws never end it. Then the command does not ship, and X413's cautions point to `CoverageStudy` alone.

## 3. Code

**New module** `validation/interval_check.py`:

- `check_interval(result, estimand=None, *, n_draws=400, n_jobs=1, random_state=None) -> IntervalCheck`
- `interval_check_refusal(result, estimand=None) -> Refusal | None`: every rule of section 1, no fit, no random number. It takes any result object. The first rule that
  refuses wins, in the order of the table.
- `interval_check_call(result, name) -> str`: the exact call to print.
- `IntervalCheck` (frozen dataclass): `estimand`, `estimate`, `interval`, `groups` (one or two `ThinGroup`: arm label, number of people, their row positions, which are
  not printed, expected followers, followers seen, their events, limits), `rows` (tuple of `IntervalCheckRow`), `seed`, `n_draws`, `level`. Methods `summary()`, `to_frame()`,
  `__repr__`, `_repr_html_`, by the summary contract. No `passed`, no verdict.
- `IntervalCheckRow`: `population`, `group_risks` (the plain mean of `m'` over the people of each group), `truth`, `requested`, `failed`, `withheld`, `shown`, `covered`,
  `too_low`, `too_high`, and the derived `coverage` (covered / shown), `coverage_range` and `coverage_all` (covered / requested). `coverage` is `nan` when
  nothing was shown, and prints as "none shown". The group limits and `coverage_range` are always 95%, whatever the level of the fit. `level` is the fit's own, and is what a row is meant to reach.

**Method.** One mixin with `check_interval(...)`, inherited by every class that `_saved_result_classes()` lists (`estimators/serialize.py:84`), so that a fit it can't check
answers with the reason and not with an `AttributeError`. `RieszResult` inherits from `TMLEResult` and is refused by `fitted_method`. An exposure ranking is no saved class; its
stored fits have the method. `CausalResult` (`study.py:302`) names the method.

**`estimand`.** May be left out when the result holds one estimate. With several, the call stops before any refit, lists the names and shows
the call for the first. Each estimate has its own groups, and one table per call is easier to read than seven.

**A draw.** `sample = data.subset(rows)`, `with_treatment`, the declaration of the subset put back, `with_outcome(..., family="binomial")`. The refit is
`estimator.refit(sample, random_state=<child seed of the draw>)` on a private copy with the bootstrap and the band off. The same child seed serves all five
populations. The stored estimator is never written to.

**Reused:** `PointTarget.truth`; `CausalData.subset`, `with_treatment`, `with_outcome`; `_bandless` (`validation/refute.py:5623`);
`map_parallel` with its thread rules (`utils/parallel.py:143`); `sample_seed_streams` (`validation/_seeds.py:14`); `recordable`; `beta_quantile` for all limits. The target comes from the
result's `ParameterKey`, and for a direct fit from the same alias builder that `study.py:9765` uses. Move that mapping into one function that both call.
`PlasmodeLaw` is not reused: it fits its own logistic treatment model, clips it, and needs a declared outcome process.

**Time.** The first refit is timed. When the whole check would take over 10 minutes at the given `n_jobs`, a `CostWarning` gives the expected time and
names `n_jobs=` and `n_draws=`. Measured on one core with logistic models at 1,000 rows: 0.03 s a refit in-sample, 0.09 s
with ten folds. The 2,000 refits of five rows then take 1 to 3 minutes. DR-TMLE took 0.9 s a refit at 400 rows, so half an hour. A stacked learner library can need hours, and the warning says so before they are spent.

**What is printed** (numbers for illustration):

```text
                       Interval check for ate
Your interval: 0.034 (0.002 to 0.066)       Draws per row: 400

The check moves the risk of the people least likely to get each treatment toward limits computed from those who did:
  A = 1: 96 people, about 1 expected to get it, 0 did
  A = 0: 41 people, about 9 expected to get it, 8 did

Risk, A = 1   Risk, A = 0   True value   Interval covers (range)    Shown  Failed  Withheld
0.00          0.21          0.019        94.8%  (92.1 to 96.7)        400       0         0
0.05          0.16          0.025        94.0%  (91.2 to 96.1)        400       0         0
0.09          0.10          0.032        94.5%  (91.8 to 96.5)        400       0         0   as fitted
0.55          0.07          0.069        68.0%  (63.2 to 72.5)        400       0         0
1.00          0.04          0.106        59.3%  (54.3 to 64.1)        400       0         0

The interval is meant to cover 95%. The rows are scenarios: each says how often the interval would hold the truth if
these people had the average risk shown. A low row does not say that your interval is wrong, and high rows do not
say that it is right.
The check assumes that your models describe everyone else, that rows are independent and that no confounder is
missing. If your outcome model leaves out a difference between these people and the others, the check can miss it.
```

When any draw failed or was withheld, the table adds the column "Covers, of all draws". Nothing else is conditional, except the sentence for a row that was left out.

### What X413 gets from this row

- `interval_check_refusal(result, name)`, importable from `cleverly.validation.interval_check`. It costs no fit. A caution prints the command only when it returns `None`,
  and otherwise "Write a simulation of data like yours and run `CoverageStudy`".
- The exact command: `result.check_interval()` when the result has one estimate, else `result.check_interval("<name>")`. X412 ships the function
  `interval_check_call(result, name) -> str` so that both rows print the same text.
- Which reasons may print it, from what the check can show:

| reason code | print the command | why |
| --- | --- | --- |
| `few_rows`, `few_events`, `poor_overlap`, `same_rows`, `not_solved`, `limits_bind` | where the refusal is `None` | the check redraws what causes them |
| `heavy_tail` | no (changed in rev 2) | it fires only for outcomes that are not yes/no, and those are refused |
| `few_clusters`, `fixed_weights` | no | such fits are refused |
| `experimental` | no | the check cannot stand in for a missing theorem |

- `check_interval()` reads no caution and no label, changes neither, and has no field that says "pass". X413 can be written against these
  two functions and this table now. It merges after X412.

## 4. Tests

Fast tests, in `tests/unit/test_interval_check.py`:

1. **Truth.** On a small discrete covariate law, each estimand's truth equals an enumeration written in the test, for two and three arms, with a
   treatment law that varies (so ATT differs from ATE). Mutations that must fail: ATT weights replaced by equal weights; the arms swapped; the group's move left out of the truth.
2. **Draws have the stated law.** The sampler is called on forced cells (one covariate cell, one arm), so that no cell is empty. Shares equal the *unlimited* `g` and
   the moved `m` within limits computed beforehand from the binomial. Mutation: `g` after the limit (a fit whose limit binds).
3. **Declared design.** On a fair randomized sample the refit of a draw has the declaration, and its treatment probabilities are exactly 0.5. With two different declared
   chances among people with equal covariates, each drawn row keeps the chance of its own source row. Mutations: the declaration not put back; the declaration permuted.
4. **One value per covariate cell.** The challenge's tree fit (`copies.py`): after averaging, the average risk equals the risk among the treated standardized by cell. Mutation: no averaging.
5. **The move.** The follower-weighted risk of the group equals the limit; people outside it are unchanged; an empty group moves to exactly 0 and 1; a group with zero chances
   uses the plain mean; a side with no move is left out; a ratio without a value is left out, or refused when it is the fitted one (`zeros.py`).
   An ATT and an ATC whose weights add to 0 are refused, and both run with positive weights (`mass.py`).
6. **The group.** Tied people stay together, also when all chances are equal. On a sample from the empty-group law the group is that covariate cell. On the challenge's data set (`grid.py`) it is
   the first two cells. In a comparison each arm has its own group and they move in opposite directions. Mutations: no divisor; doubling steps; one arm only.
7. **The numbers are right.** For the arm-only fit of `grid.py` the exact coverage of each of its three populations is a binomial sum, written in the test. The rows agree within 3.5
   simulation errors at a fixed seed (a unit test of its own; the screen uses the exact tests of section 5). Mutation: the truth of the fitted population used in every row.
8. **Counting.** A stub estimator that fails, withholds, covers or misses on given draws gives the exact counts, both coverages and the ranges, at 0, at all, and with none shown. A fit at level 90% changes
   `level` and leaves the 95% limits and ranges.
   A real draw with an empty arm, which raises, is counted as failed, one whose refit shows no interval as withheld, and a real draw with two people in an arm that shows an interval as shown. A `TypeError` stops the call.
9. **Nothing changes.** The result's estimates, standard errors, intervals, statuses, labels, random state and saved bytes are identical before and after. Same seed gives the same table for `n_jobs` 1 and 2.
10. **Refusals.** One fit for each row of the table in section 1, with code and text, and no refit made. `interval_check_refusal` agrees with the call on every kind of
    `tests/unit/_capability_sweep_support.py:3758`, and every class of `_saved_result_classes()` has the method, also after a load.
11. **Print.** Summary fixtures for the summary contract; no output holds the words "pass", "valid" or "supported".
12. **Folds and repeats.** A fold-evaluated fit and a fit with three repeats run. The populations use the first split's predictions, and each refit keeps the number of folds, the repeats and the evaluation of the fit. Who is in which fold is drawn anew.

## 5. Evidence

No registered study: the row adds no estimator, variance, interval or critical value. It adds a new reported quantity, so it needs the exact-law tests of section 4 and a committed screen
([cautions, section 4](../../guide/cautions.md#4-when-a-study-is-needed)). That section's screen (1,000 draws, spread of the standard error, coverage without a caution) is for a quantity that is an
estimate with an interval. This quantity is itself a coverage, so the screen asks three other questions. Seeds, laws and criteria are fixed in the script before the run.

**A. Is the table right?** Three fixed data sets: the challenge's `grid.py`, one from the empty-group law, one with good overlap (ATE, ten folds). A second program imports nothing from the
new module and takes nothing from the command's output. From the fit's stored predictions and the data it

1. finds the groups itself, by scoring every candidate set in a plain loop;
2. builds the populations and their truths by its own sums;
3. draws 4,000 samples of its own per population and refits. For `grid.py` it needs no draws: the coverage of the interval is the binomial sum, and an empty arm or a single kind of
   outcome among about 1,900 treated people has a probability under 1e-15. The prototype showed all 4,000 intervals in each row.

The command runs with `n_draws=4000`. **Criterion, structure:** the same people in each group (by row position), the same list of rows, and truths equal to 1e-10. **Criterion, rates:** for each row five rates agree.

| rate | the two simulated data sets | `grid.py` |
| --- | --- | --- |
| failed, withheld, shown, each of all draws | Fisher's exact test, two-sided, at 0.0005 | exactly 0, 0 and 4,000 |
| covered, of all draws | the same | exact binomial test against the sum, two-sided, at 0.0005 |
| covered, of shown | the same, on the two counts of shown draws. Skipped when either side shows none: then the rate of shown draws decides | the same number as the line above |

With at most 13 rows and five rates, right code misses somewhere with probability at most 0.033. With 4,000 shown on each side, a row that covers 0.92 where 0.95 is right is found with probability 0.97, and one that covers
0.98 with over 0.99. With 2,000 shown the two are 0.63 and 0.96. A random loss of half the intervals is found with probability 1 to every printed digit. A miss is a discrepancy to explain before anything else runs.
*Controls that must fail:* a copy whose truth leaves out the group's move; one that considers only "everyone" as a group; one that drops half of the shown intervals.

**B. Does it find the known failures?** Each law: 60 data sets, the command at its default 400 draws. **Criterion:** a row under 90% in at least 48 of 60. With 42 to 47 the result is open: 60 more data sets, and 96 of 120 are needed.

**Counting, B and C.** A data set whose own fit shows no interval is replaced by the next seed, and the number replaced is reported. A row in which no interval was shown is never "under 90%" in B. A row that was left out counts for nothing.

| law, estimate `ey1` unless named | true coverage of the interval | role |
| --- | ---: | --- |
| empty group: 8% of 1,200, chance 0.01, declared | 0.60 | criterion |
| 4% of 6,000, chance 0.01, limit 0.05, risk 0.65 and risk 0.35 | 0.38, 0.76 | criterion, each |
| 2.1% of 4,000, chance 0.015 | 0.71 | criterion |
| 0.4% of 6,000, chance 0.003 | 0.77 | criterion |
| 1% of 4,000, chance 0.02 | 0.81 | criterion |
| errors that cancel: the challenge's law of finding 5 | 0.61 | criterion |
| a visible difference outside the group: both laws of the challenge's round two, 30,000 and 40,000 rows, 10 data sets each | 0.67, 0.76 | reported: expected to show no low row. The docs quote it as the known blind spot |
| 5% of 2,000, chance 0.03 | 0.84 | reported: the share of data sets with a low row. The weakest known case |
| opposite groups, ATE: the challenge's law of finding 8, 10,000 rows, 20 data sets (0.6 s a refit) | 0.68 | reported |

**C. Does it cry wolf?** Each ordinary law: 60 data sets. **Criterion, each law:** at most 6 of 60 have an alarm. An alarm is a row under 90%, or a row in which fewer than 90% of the draws show an interval.

| law | true coverage |
| --- | ---: |
| good overlap: `ey1` at 200 rows; `ey1`, ATE, ATT, risk ratio at 1,000 rows; ATE with ten folds; three arms with chances 0.5, 0.3, 0.2, 1,000 rows, difference of the second and the first | 0.95 to 0.98 |
| DR-TMLE, 400 rows, five folds, 10 data sets (0.9 s a refit) | reported, no criterion |
| poor overlap at 1,000 rows (`ey1` and ATE); the sound law with 4% at a chance of 0.00125 | about 0.97, 0.94. Reported, no criterion: a group there has hardly any followers. The docs quote the share |

**Chance to pass, computed.** These are exact binomial sums for independent data sets. B: a law found in 90% of data sets passes with probability over 0.999, one found in 80% with 0.69, in 75% with 0.27, in 50% with under 0.0001. The prototype found
the seven criterion laws in 83 of 84 checks. C: a law with an alarm in 3% of data sets passes with probability 0.998, at 5% with 0.97, at 10% with 0.61, at 20% with 0.03. All seven laws together, each with its own seeds, pass with 0.99 at 3% each and 0.81 at 5% each. The prototype had no low row in 107 data sets, at 150 draws,
which is noisier than 400. It did not count draws without an interval as an alarm.

**Reading.** If one or more criterion laws miss B or C, the group rule gets its one repair and the full screen runs again with new seeds. A second miss, of any criterion law, ends the row (section 2a). A miss in A is explained and, if it is a fault, repaired and A run again with new seeds before
anything ships. No criterion is moved after the run. The cheap parts run first: A; then 0.4% of 6,000 and 1% of 4,000 from B, and 200 rows and ten folds from C; then the rest.
**Budget.** One refit took 0.015 to 0.05 s in-sample and 0.09 s with ten folds, so a law costs 0.5 to 3 CPU-hours. The three-arm law of finding 8 and DR-TMLE take about 7 and 5 more. In all about 45 CPU-hours: two cloud runners with 4 cores, in shards by law. The script and a table
of one line per data set and row are committed under `tests/studies/` and `tests/canonical/` by the pattern of a non-registered table, and the docs page quotes them. No R comparator.

## 6. Plots and assessment

- **Plots:** none added. `IntervalCheck` has no `plot()`. Every plot of a result is unchanged, because the check stores nothing on the result.
- **Refutation, validation, sensitivity:** unchanged. The check is a method beside `validate()` and is not a row of the capability table, so `assess()` and
  `run_all()` never start 2,000 refits by themselves.
- **New classes:** `IntervalCheck`, `IntervalCheckRow`, `ThinGroup`. No new estimator, engine, target family, estimand, support key or sweep kind.

**One way and not three.** The user guide names `check_interval()` as the way to check an interval, and `CoverageStudy` where it refuses. `refute(tests=("plasmode",))` stays for what it is: a test
that the analysis returns an effect *you* declare, also over time and with missing values. The guide's sentences that offer it as a coverage check without a simulator go
(`docs/user-guide/inference.md:207`, `methods-learners.md:606`). No code of it changes.

## 7. Docs

| page | change |
| --- | --- |
| `docs/user-guide/inference.md` | a first section "Check the interval on data like yours", before "Run a coverage study of your own setup", which becomes the way for refused fits. What a low row means, and that a sound fit can show one. Remove the plasmode paragraph |
| `docs/user-guide/refutation.md`, `methods-learners.md`, `assessment.md` | one sentence each that points to the command |
| `docs/technical-reference/validation-methods.md` | "Interval check" beside "Coverage studies": the population, the five rows, the group rule, the screen, all of "What it cannot show" |
| `docs/technical-reference/scope-and-refusals.md` | the refusals of section 1 |
| `docs/api/results-assessment.md`, `sensitivity-validation.md` | the functions and the three classes |
| `docs/references.md` | Petersen et al. (2012): add section 4.1 to the entry |
| `docs/user-guide/run-time-and-memory.md` | 2,000 refits, `n_jobs` |
| `docs/roadmap.md` | a part of X82 for other outcomes, strata, clusters, weights, missing values, visits and collaborative TMLE, which the refusals name |
| `tests/docs_map.py`, `tests/tiers.py` | the new module and test files |

No page calls a result of the check a pass, and none says that it lifts a label or a caution.

## 8. Order of work

1. Target mapping in one function, then truth, draws, group, move, with tests 1 to 7.
2. The call, refusals, `interval_check_refusal` and `interval_check_call`, print, with tests 8 to 12.
3. The screen: design read by the reviewer, then run.
4. Docs, docs review, pull request.

It waits for no row. X413 merges after it. No shared file with X352, X385 or X392, apart from one mixin in the result classes.

## 9. Choices made

None is open. The challenge raised no objection to them.

| question | answer |
| --- | --- |
| other outcomes in a later version? | when a user asks. A score with declared ends could follow with 0 and 1 replaced by its ends and only two values drawn. A cost cannot get the four extra rows |
| five rows, or three? | five. With three, the group of three expected followers is missed |
| default draws | 400, error 1.1 points. 200 would halve the time at 1.5 points |
| all estimates in one call? | no. One name per call, because each has its own groups |
| remove `plasmode` from point fits? | not in this row. It answers another question, and X414 can look at it with the docs |
