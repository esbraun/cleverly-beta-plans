# X412 plan: check an interval on data simulated from the user's own fit

Rev 1, 2026-12-31

Row: [scope.md](scope.md). Rule it serves: [cautions](../../guide/cautions.md). Code is cited at cleverly-tmle `83bee4ba`.
Paths without a folder are under `src/cleverly/`. Statistical row. No library code exists yet.

**In short.** `result.check_interval()` builds a population from the user's own fit, draws 400 samples from it, runs the same
analysis on each and counts how often the interval holds the known truth. It does the same in four more populations, in which the
outcome of one thin group of people differs as far as, or half as far as, the data allow. It prints five rows. It never says "pass".

## 0. Sources

| source | read | what it gives |
| --- | --- | --- |
| Petersen, Porter, Gruber, Wang & van der Laan (2012), *Stat Methods Med Res* 21(1):31-54 | sections 4 to 5.1, author manuscript PMC4107929, through a page reader that returned short quotes and paraphrase, on 2026-12-31. The same section in the working-paper PDF (2.4.1, pp. 19-22) | the "as fitted" population: resample the covariates, draw treatment from the fitted `g_n`, draw the outcome from the fitted outcome model, truth is the G-computation value of the original sample. The authors call its answer "optimistic" and say why: it leaves out a wrong model |
| Franklin, Schneeweiss, Polinski & Rassen (2014), *CSDA* 72:219-226 | not read here; `docs/references.md` records a first-hand reading | the design of the shipped `plasmode` |
| Clopper & Pearson (1934) limits for a proportion | standard; no page is cited for it. The implementer adds a locator to `docs/references.md` only after reading one | the limits of a yes/no outcome in a group |

The four extra populations are this row's own construction. No source is claimed for them. They need none: each is a fully
specified population with a computed truth, and the output states what was assumed. The choice of the group is a rule for picking a
scenario and carries no coverage claim.

## 1. Scope

**Ships.** `check_interval()` on a one-visit fit with independent rows:

- methods: `TMLE` (in-sample, cross-fitted, fold-evaluated, repeated splits) and `DRTMLE`;
- a treatment with two or more arms, estimated or declared treatment probabilities;
- yes/no and continuous outcomes, with or without declared bounds;
- arm means, differences, ATT and ATC, risk ratios and odds ratios, each also within a stratum;
- fits made through `CausalStudy` and direct `TMLE(...).fit(...)` results.

**Refused**, before any refit. Every text ends with the same way out: "Write a simulation of data like yours and run
`CoverageStudy` (user guide, Inference, 'Run a coverage study of your own setup')."

| fit | code | condition printed |
| --- | --- | --- |
| clusters | `implementation_gap`, X82 | the check draws independent rows. Rows in a cluster depend on each other, and the fit has no model of that dependence |
| weights, replicate weights, two-phase samples | `implementation_gap`, X82 | the check has no model of how the weights arise |
| a missing outcome or treatment, or an intermediate variable | `implementation_gap`, X82 | the check does not yet draw which values are missing (or the intermediate) |
| several visits, survival, mediation, a dose, a policy, a tilt, a learned rule, a working model, natural-course estimates, external data, Riesz fits | `implementation_gap`, X82 | the check covers means and comparisons of treatment groups at one visit. This is an estimate of `<kind>` |
| collaborative TMLE | `implementation_gap`, X82 | its treatment model is chosen for the estimate and does not describe how treatment was given |
| `AdaptiveIPTW` | `implementation_gap`, X82 | the fit has no outcome model to simulate from |
| the estimate shows no interval | `invalid_declaration` | there is no interval to check: `<the status's own reason>` |
| a fit with `split_plan=` | `invalid_declaration` | the plan labels the rows of the data, and the check draws new rows. Refit without `split_plan=` |
| a result without its estimator | `invalid_declaration` | the result does not hold the settings needed to refit |

Refusing collaborative TMLE and missing outcomes is a choice for a small first version, not a limit of theory.

**Out of scope.** The bootstrap interval, bands and adjusted p-values (the check reads `.ci` alone and refits with
`n_bootstrap=0` and no band); any change to an estimate, standard error, interval, label or status.

## 2. Theory

**Population.** Let `W_1..W_n` be the sample's covariate rows, `g(a | W_i)` a treatment law and `m(a, W_i)` an outcome mean. A
draw takes `n` rows from `W_1..W_n` with replacement, a treatment from `g` and an outcome with mean `m`. The rows are independent and
identically distributed, there is no missing confounder, and every truth is a finite sum:

- `ey[a] = (1/n) sum_i m(a, W_i)`; difference, risk ratio and odds ratio follow from the two sums;
- `att = sum_i g(v | W_i) {m(v, W_i) - m(r, W_i)} / sum_i g(v | W_i)`, and `atc` with `g(r | W_i)`;
- within a stratum the sums run over its rows.

`PointTarget.truth` (`validation/_point_generated.py:489`) has these sums and is reused. The truth reads `m` and `g` only, never a refit.

**Treatment law.** The declared probabilities when the fit has them, else the fit's own predictions *before* any limit
(`nuisance.propensity.values`, `estimators/_nuisance.py:222`, documented there as untruncated). So the bias that a limit causes is in
the check. With `repeats=R` the first split's predictions are used, here and for the outcome.

**Outcome mean "as fitted".** The initial outcome predictions `nuisance.outcome.arms`, put back on the outcome's scale. The scope
says "with the fitted effect". The effect in this population is the plug-in value of the outcome model, as in Petersen et al., and
not the TMLE estimate. The targeted predictions would match the estimate, but they differ for each estimand, and with small
propensities they carry the noise of the correction. The output prints the truth of each population, so nothing is hidden.

**Outcome draws.** Yes/no: Bernoulli with mean `m`. Continuous without declared bounds: `m` plus a residual drawn from the sample's
residuals, centred within each arm, so the mean is exactly `m` and the sample's skew is kept. Continuous with declared bounds `[lo, hi]`:
a beta distribution on `[lo, hi]` with mean `m`, whose spread matches the residual variance, so that no value leaves the bounds.

**In-sample fits with a flexible learner.** The stored predictions are used here too. A second generator, from models fitted out of fold, was tried
for a forest with a yes/no outcome and gave the same answer (86 against 87), so it is not built. For a continuous outcome without declared bounds it could
not run at all, because the library refuses cross-fitting there.

**The thin group.** One group is chosen, by one rule, for the estimate that is checked:

1. For each arm `a`, sort the people by `g(a | W)` and take nested sets `S`: the people least likely to get `a`, up to 1, 2, 4, 8, ...
   expected followers `sum_S g(a | W_i)`, and everyone. People with equal chances stay together. For a stratum's estimate only its rows count.
2. For each `S`, take the followers seen in it (those with `A = a`) and 95% limits `L, U` for their mean outcome. Yes/no: Clopper-Pearson.
   Continuous: Student t limits, cut to the declared bounds, or to the lowest and highest outcome seen when none are declared.
   With no follower (one, if continuous) the limits are the ends themselves: 0 and 1, or those bounds.
3. Move the outcome mean of arm `a` in `S` so that its follower-weighted mean equals `U`:
   `m' = m + lambda (hi - m)`, with `lambda` in `[0, 1]` solved in closed form; toward `L` in the same way with `lo`. `m'` stays inside `[lo, hi]`.
4. Score = the larger change that the two limits make in the true value, over the reported standard error (on the log scale for a ratio), divided by
   `sqrt(1 + r)`. `r` is how many followers of the rarer outcome are expected in `S` as fitted; for a continuous outcome, all followers.
   The divisor is there because a group with many followers reveals its own outcome, and the interval then allows for it.
5. Take the arm and set with the highest score.

**Five populations.** The chosen group's mean is at `L`, halfway from fitted to `L`, as fitted, halfway to `U`, and at `U`. A side on which
the limit does not lie beyond the fitted mean is left out, and the output says so. Halfway is needed because the limit is not always
the worst place (section 2a).

**What it cannot show**, and prints: a missing confounder; an outcome more extreme than any seen, when no bounds are declared; a
thin group that the treatment model does not see; dependence between rows; a gap in the theory of the method.

**Linear-remainder check.** Not applicable. The row ships no estimator and no interval.

**Simulation error.** `sqrt(p (1 - p) / shown)` per row: 1.1 points at 95% with 400 draws. All five rows use the same random numbers,
so rows are compared with less noise than that.

## 2a. Early challenge

Prototype: [proto.py](evidence/plan/proto.py). It runs the shipped `TMLE` on the laws of X411 and X413. Each line is 12 data sets from
the law, each checked with 150 draws a row (simulation error 1.8 points; the lowest of five rows is therefore about 2 points too low).

**1. Can it work at all?** Yes. The check shows the miss on each known failing law, while the "as fitted" row alone shows it on none of them.
On ordinary laws all rows stay near 95% ([run 3](evidence/plan/run3-final-rule.txt)).

| law, estimate `ey1` unless named | the interval's true coverage | "as fitted" row, median | lowest of five rows: 10%, median, 90% of data sets | data sets with a row under 90 |
| --- | ---: | ---: | --- | ---: |
| 8% of 1,200 people, chance 0.01, declared (the empty group) | 0.60 | 94 | 55, 59, 63 | 12 of 12 |
| 4% of 6,000, chance 0.01, limit 0.05, risk 0.35 | 0.76 | 94 | 1, 9, 51 | 12 of 12 |
| 2.1% of 4,000, chance 0.015 | 0.71 | 97 | 68, 70, 73 | 12 of 12 |
| 0.4% of 6,000, chance 0.003, limit 0.05 | 0.77 | 95 | 67, 75, 88 | 11 of 12 |
| 1% of 4,000, chance 0.02 | 0.81 | 96 | 79, 84, 88 | 12 of 12 |
| 5% of 2,000, chance 0.03 | 0.84 | 96 | 87, 89, 91 | 6 of 12 |
| yes/no, good overlap, 200 rows | 0.96 | 97 | 93, 95, 97 | 0 |
| yes/no, good overlap, 1,000 rows, ATE | 0.97 | 96 | 91, 95, 96 | 0 |
| the same with ten folds | | 96 | 93, 95, 97 | 0 |
| the same, ATT | 0.98 | 96 | 92, 95, 97 | 0 |
| yes/no, fair overlap, 1,000 rows | 0.98 | 96 | 94, 95, 96 | 0 |
| yes/no, poor overlap, 1,000 rows | 0.97 | 97 | 88, 92, 95 | 3 of 12 |
| normal outcome, 200 rows | 0.96 | 95 | 90, 94, 95 | 1 of 12 |
| normal outcome, 1,000 rows | 0.97 | 96 | 93, 94, 95 | 1 of 12 |
| 6% treated, about 4 events among them, ATE | 0.97 | 95 | 93, 95, 96 | 0 |

True coverage is from 200 or 400 data sets (error 0.01 to 0.025). It is blank where only the 12 were drawn. Poor overlap shows a row under 90 in a quarter of the data sets although its own coverage is fine: the row
says what would happen if the few people hardly ever treated differed, and the data do not exclude that.

Two simpler rules were tried first and failed:

| rule | result |
| --- | --- |
| choose the group by the largest move alone (no divisor) | misses the two smallest groups: 6% of data sets show a row under 90 where the interval covers 0.77 and 0.81. It picks "everyone", whose outcome the sample reveals ([run 1](evidence/plan/run1-rule-largest-move.txt)) |
| the two limits without the halfway points | misses the group with three expected followers: 17% ([run 2](evidence/plan/run2-two-limits.txt)). The interval covers least when that group's risk is in the middle: 0.87 at a risk of 0.5, 0.92 at 0.9 ([sweep](evidence/plan/sweep.txt)) |

**2. Which routes reach the code?**

| route | answer |
| --- | --- |
| folds drawn anew in each refit, fold-evaluated fits, repeats | covered; a refit runs the stored estimator (`TMLE.refit`, `estimators/tmle.py:4465`), test in section 4 |
| `split_plan=`, clusters, weights, missing values, intermediate | refused |
| declared probabilities | covered: they travel with the drawn rows (`KnownMechanism.subset`, `data/known_mechanism.py:688`) |
| `conditional_form="known_score"` | covered: the ATT's population value is the same sum |
| strata | covered; the group is chosen inside the stratum |
| loaded results | covered when the estimator is stored, otherwise refused |
| contrasts made afterwards with `result.contrast()` or `.ratio()` | refused: they are not in `result.estimates`. The text names the estimates that are |
| a draw with an empty arm, or with one kind of outcome only | the refit fails or withholds; it is counted and never redrawn. The shipped plasmode redraws (`_point_generated.py:1081`), which hides these samples |
| unconverged fits | the refit's own status decides: shown or withheld |
| a refit error that is not a numerical failure | stops the check (`recordable`, `validation/_failures.py:71`) |

**3. Which input would break the rule?** The hardest ones tried or known:

- A group with three expected followers: the lowest row has median 89, against a true 84. Weakest detection of the known laws.
- A group the treatment model does not see. By construction nothing is shown. Printed as a limit.
- A very skewed cost: the check can only know the sample's own skew: for a log-normal cost with SD 2 the interval covers 0.89, and the "as fitted" row reads 58, 91 and 96 at the 10%, 50% and 90% of data sets. One huge value in the sample makes the low readings.
- Few rows in a fold: a fold-evaluated fit with about 20 treated of 400 in ten folds covers 0.98 and the check reads 98 to 100 ([run](evidence/plan/thinfold.txt)). The failing laws of X391 and X406 were not tried. They are in the screen.
- A flexible learner: an in-sample forest with leaves of 2 rows on 400 rows. With a normal outcome the interval covers 0.84 and the row reads 77 (12 data sets). With a yes/no outcome it covers 0.92 and the row reads 87. So the check sees the overfitting and reads somewhat too low, because a population built from a forest is rougher than the smooth truth ([runs](evidence/plan/forest.txt)).

**4. What ends the row?** The screen of section 5 fails on a law that the scope names, after one repair of the group rule. Then the command
does not ship, and X413's cautions point to `CoverageStudy` alone.

## 3. Code

**New module** `validation/interval_check.py`:

- `check_interval(result, estimand=None, *, n_draws=400, n_jobs=1, random_state=None) -> IntervalCheck`
- `interval_check_refusal(result, estimand=None) -> Refusal | None`: every rule of section 1, no fit, no random number. The first rule that
  refuses wins, in the order of the table.
- `IntervalCheck` (frozen dataclass): `estimand`, `estimate`, `interval`, `group` (`ThinGroup`: arm label, people, expected followers,
  followers seen, their mean outcome, fitted mean, limits, whether the ends are declared), `rows` (tuple of `IntervalCheckRow`), `seed`,
  `n_draws`, `level`. Methods `summary()`, `to_frame()`, `__repr__`, `_repr_html_`, by the summary contract. No `passed`, no verdict.
- `IntervalCheckRow`: `population` (`"lower limit"`, `"halfway lower"`, `"as fitted"`, `"halfway upper"`, `"upper limit"`), `group_mean`, `truth`, `requested`,
  `failed`, `withheld`, `shown`, `covered`, `too_low`, `too_high`, and the derived `coverage` (covered / shown), `coverage_se` and
  `coverage_all` (covered / requested). `coverage` is `nan` when nothing was shown.

**Method.** One mixin with `check_interval(...)`, inherited by `TMLEResult`, `LongitudinalResult`, `MediationResult`, `AdaptiveTMLEResult`,
`DoseResponseResult`, `ContinuousSurvivalResult` and `ContinuousLongitudinalResult`, so that a fit it can't check answers with the reason and
not with an `AttributeError`. `RieszResult` inherits from `TMLEResult` (`riesz/result.py:203`) and is refused by `fitted_method`.

**`estimand`.** May be left out when the result holds one estimate. With several, the call stops before any refit, lists the names and shows
the call for the first. Each estimate has its own thin group, and one table per call is easier to read than seven.

**Reused:** `PointTarget.truth`; `CausalData.subset`, `with_treatment`, `with_outcome`; `_bandless` (`validation/refute.py:5623`);
`map_parallel` with its thread rules (`utils/parallel.py:143`); `sample_seed_streams` (`validation/_seeds.py:14`); `recordable`. The target comes from the
result's `ParameterKey`, and for a direct fit from the same alias builder that `study.py:9765` uses. Move that mapping into one function that both call.
`PlasmodeLaw` is not reused: it fits its own logistic treatment model, clips it, and needs a declared outcome process.

**Time.** The first refit is timed. When the whole check would take over 10 minutes at the given `n_jobs`, a `CostWarning` gives the expected time and
names `n_jobs=` and `n_draws=`. Measured at 1,000 rows with logistic models: 0.02 to 0.09 s a refit in-sample and 0.08 to 0.14 s
with ten folds. The 2,000 refits then take 1 to 5 minutes on one core. A stacked learner library can need hours, and the warning says so before they are spent.

**What is printed** (numbers for illustration):

```text
                     Interval check for ey1
Your interval: 0.114 (0.087 to 0.141)      Draws per row: 400

The group that matters most: the 96 people least likely to get A = 1
(about 1 expected to get it, 0 did). Your data leave their average outcome open.

Their average outcome   True value   Interval covers   Shown   Failed   Withheld
0.00                    0.107        94.8% (1.1)         400        0          0
0.05                    0.111        94.0% (1.2)         400        0          0
0.09  as fitted         0.114        94.5% (1.1)         400        0          0
0.55                    0.151        68.0% (2.3)         400        0          0
1.00                    0.187        59.3% (2.5)         400        0          0

The interval is meant to cover 95%. Where it misses, it is mostly too low.
In brackets: simulation error, in points.
This check assumes that your models describe everyone else, that rows are independent and
that no confounder is missing. It cannot show that an interval is right.
```

The line on the direction prints when, in a row more than three simulation errors under the level, at least 80% of the misses lie on one side. For a
continuous outcome without bounds one more sentence prints: "No bounds are declared, so the check used the lowest and highest
outcome in your data. A more extreme value could make the interval miss more often." When failed and withheld draws exceed 5% in
a row, the table adds the column "Covers, of all draws".

### What X413 gets from this row

- `interval_check_refusal(result, name)`, importable from `cleverly.validation.interval_check`. It costs no fit. A caution prints the command only when it returns `None`,
  and otherwise "Write a simulation of data like yours and run `CoverageStudy`".
- The exact command: `result.check_interval()` when the result has one estimate, else `result.check_interval("<name>")`. X412 ships the function
  `interval_check_call(result, name) -> str` so that both rows print the same text.
- Which reasons may print it, from what the check can show:

| reason code | print the command | why |
| --- | --- | --- |
| `few_rows`, `few_events`, `poor_overlap`, `same_rows`, `not_solved`, `limits_bind` | yes | the check redraws what causes them |
| `heavy_tail` | yes, with the sentence on unseen values | it repeats the sample's skew only |
| `few_clusters`, `fixed_weights` | never fires where the check runs | such fits are refused |
| `experimental` | no | the check cannot stand in for a missing theorem |

- `check_interval()` reads no caution and no label, changes neither, and has no field that says "pass". X413 can be built against these three
  functions and this table before X412 merges.

## 4. Tests

Fast tests, in `tests/unit/test_interval_check.py`:

1. **Truth.** On a small discrete covariate law, each estimand's truth equals an enumeration written in the test, for two and three arms and in a stratum, with a
   treatment law that varies (so ATT differs from ATE). Mutations that must fail: ATT weights replaced by equal weights; the arms swapped; the group's shift left out of the truth.
2. **Draws have the stated law.** 200,000 drawn rows: the treatment share per covariate cell equals the *unlimited* `g`, and the outcome mean per cell and arm
   equals `m` in all five populations and for the three outcome kinds. Mutations: `g` after the limit (a fit whose limit binds); residuals not centred.
3. **The shift.** The follower-weighted mean of the group equals the limit; people outside the group and the other arm are unchanged; the mean stays in range; an
   empty group moves to exactly 0 and 1.
4. **The group.** Tied people stay together. On a sample from the empty-group law the group is that covariate cell. Mutation: without the divisor
   the 0.4% group is missed.
5. **Counting.** A stub estimator that fails, withholds, covers or misses on given draws gives the exact counts and both coverages. A draw with an empty arm is counted as failed. A `TypeError` stops the call.
6. **Nothing changes.** The result's estimates, standard errors, intervals, statuses, labels, random state and saved bytes are identical before and after. Same seed gives the same table for `n_jobs` 1 and 2.
7. **Refusals.** One fit for each row of the table in section 1, with code and text, and no refit made. `interval_check_refusal` agrees with the call on every kind of `tests/unit/_capability_sweep_support.py:3758`.
8. **Print.** Summary fixtures for the summary contract; no output holds the words "pass", "valid" or "supported".
9. **Bounds.** With declared bounds no drawn outcome leaves them, including in a cross-fitted fit, which needs them.

## 5. Evidence

No registered study: the row adds no estimator, variance, interval or critical value. It adds a new reported quantity, so it needs the exact-law tests of section 4 and a committed screen
([cautions, section 4](../../guide/cautions.md#4-when-a-study-is-needed)). The quantity is itself a coverage, so the screen compares it with the coverage it should find.

**Screen.** Each law: 60 data sets, `check_interval()` at its default 400 draws a row. Beside it the interval's true coverage from 4,000 data sets of the law.
Seeds, laws and criteria are fixed in the script before the run.

| law | group | true coverage of the interval | criterion |
| --- | --- | ---: | --- |
| empty group: 8% of 1,200, chance 0.01, declared | named in the scope | 0.60 | the lowest row is under 90% in at least 80% of data sets |
| 4% of 6,000, chance 0.01, limit 0.05, risk 0.65 and 0.35 | X413 | 0.38, 0.76 | same |
| 2.1% of 4,000, chance 0.015 | X413 | 0.71 | same |
| 0.4% of 6,000, chance 0.003 | X413 | 0.77 | same |
| 1% of 4,000, chance 0.02 | X413 | 0.81 | same |
| 5% of 2,000, chance 0.03 | X413 | 0.84 | the median lowest row is under 91.5%. Reported as the weakest case |
| yes/no outcome, good overlap, four fits: `ey1` at 200 and at 1,000 rows, ATE at 1,000 rows in-sample and with ten folds | ordinary | 0.95 to 0.97 | "as fitted" between 92% and 99% in at least 85% of data sets, and the median lowest row at 92.5% or more |
| normal outcome, 200 and 1,000 rows | ordinary | 0.95 to 0.96 | same |
| good overlap at 1,000 rows, three fits: three arms, ATT, risk ratio | ordinary | measured | same |
| log-normal cost, SD 2 | cost | about 0.89 | reported, no criterion: the check cannot see an unseen value |
| the thinnest-fold law of X391, 0.60 there, and one of X406 | X413 | measured on the build's own main | reported: the "as fitted" row against the true coverage. The fault there is in the formula, so it needs no other population |
| poor overlap, 1,000 rows; a forest without cross-fitting, normal outcome | reported | 0.97; 0.84 | reported, no criterion |

**Chance to pass, computed.** A failing law passes at 48 of 60. If the check finds it in 90% of data sets that has probability 0.994, at 92% 0.999. The
prototype found the first five laws in 59 of 60 checks. A check that finds a law in half of the data sets passes with probability under 0.00001. For an ordinary law, a row whose true coverage is 0.95 to 0.97,
varying by up to 1 point between data sets, lands between 92% and 99% in 94% to 99.7% of data sets, so 51 of 60 is reached with probability over 0.99. The median
of the lowest row was 94 to 95 in the prototype, which reads 2 points too low at 150 draws, so 92.5 is reached almost surely. A generator that is off by 5 points of coverage fails.

**Reading.** A named failing law that misses its criterion gets one repair of the group rule and a full new screen with new seeds, and otherwise ends the row (section 2a). An
ordinary law that misses it means a fault in the generator or the count, to be found before anything ships. No criterion is moved after the run.
**Budget.** 21 fits x 60 data sets x 2,000 refits = 2.5 million refits. At 0.02 to 0.04 s in-sample, 0.08 s for the cross-fitted law and 0.14 s for the forest, about 40 CPU-hours: two cloud runners with 4 cores, in shards by law. The script and a table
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
| `docs/user-guide/inference.md` | a first section "Check the interval on data like yours", before "Run a coverage study of your own setup", which becomes the way for refused fits. Remove the plasmode paragraph |
| `docs/user-guide/refutation.md`, `methods-learners.md`, `assessment.md` | one sentence each that points to the command |
| `docs/technical-reference/validation-methods.md` | "Interval check" beside "Coverage studies": the population, the five rows, the group rule, the screen, what it can't show |
| `docs/technical-reference/scope-and-refusals.md` | the refusals of section 1 |
| `docs/api/results-assessment.md`, `sensitivity-validation.md` | the function and the three classes |
| `docs/references.md` | Petersen et al. (2012): add section 4.1 to the entry |
| `docs/user-guide/run-time-and-memory.md` | 2,000 refits, `n_jobs` |
| `docs/roadmap.md` | a part of X82 for clusters, weights, missing values, visits and collaborative TMLE, which the refusals name |
| `tests/docs_map.py`, `tests/tiers.py` | the new module and test files |

No page calls a result of the check a pass, and none says that it lifts a label or a caution.

## 8. Order of work

1. Target mapping in one function, then truth, draws, group, shift, with tests 1 to 4.
2. The call, refusals, the three functions for X413, print, with tests 5 to 9.
3. The screen: design read by the reviewer, then run.
4. Docs, docs review, pull request.

It waits for no row. X413 merges after it. No shared file with X352, X385 or X392, apart from one mixin in the result classes.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| five rows, or three? | five. With three, the group of three expected followers is missed |
| default draws | 400, error 1.1 points. 200 would halve the time at 1.5 points |
| all estimates in one call? | no. One name per call, because each has its own thin group |
| remove `plasmode` from point fits? | not in this row. It answers another question, and X414 can look at it with the docs |
