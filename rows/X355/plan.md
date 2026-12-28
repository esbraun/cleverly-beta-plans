# X355 plan: refuse a policy that asks for a treatment history that no unit has

Rev 1, 2026-12-28

Code is cited at cleverly-tmle main `e5b8b2c1`. `sequential`, `hazard`, `estimator`, `frequency` and `regimen` are modules of `src/cleverly/longitudinal/`. The scripts are in [probes/](probes/), with numbers and commands in [probes/results.md](probes/results.md).

**In short.** A stochastic policy can ask for a treatment that no unit received after a given treatment history. The outcome model then makes up the answer, and the fit shows a narrow interval. In the case below the interval covers the truth in 0 of 100 samples and the result reads `supported`. The shipped check does not see it, because the treatment level itself was observed, only after other histories. This row does two things. It refuses the fit when the policy would have sent at least 10 of the observed units to a history that none of them has. And it extends the shipped warning about nearly impossible treatments, which skips policies today, to policies.

## 0. Sources read

| source | what it gives |
| --- | --- |
| [scope.md](scope.md), and X347's [second repeat](../X347/independent-plan-review-repeat-2.md) and [check](../X347/independent-plan-review-repeat-2-check.md) | the finding, on one law |
| [X347 plan](../X347/plan.md) rev 6 | the neighbouring refusals (section 8) |
| `docs/technical-reference/longitudinal-tmle.md`, "Known stochastic policies", "A treatment at several nodes on the hazard path", and `:170`, on `share_at_risk_below_bound` | the positivity condition ("positivity of the regimen along every path it puts mass on"), and the shipped warning |
| the code named in section 3 | the behavior today |

No paper was read. Section 2 is arithmetic on the sample and a binomial tail.

## 1. Scope

**Three routes accept such a policy today.** The scope named the first. In each, the level the policy asks for has no row, and the answer is the learner's.

| route | case | today |
| --- | --- | --- |
| hazard model, several treatment visits, no later covariates | "late start": nobody who skipped treatment at visit 1 starts later, and the policy starts 30% of them. 3 visits, 2,000 rows, main-effect logistic learners | mean estimate .221 for a truth of .274, mean standard error .0084, covers in 0 of 100, reads `supported` (row `G62.three_node`) |
| the same, iterated mean | the same | .220, covers in 0 of 100, `experimental` |
| one baseline treatment, both models | every unit that took level 1 is censored at visit 2, and the policy draws level 1 with probability .5. Horizon 2, 600 rows | two learners that differ only at that level: .268 and .289 (hazard), .302 and .492 (iterated mean), each with an ordinary interval |

When 15% of the eligible units do start late, both models cover in 95 of 100. Fits with covariates after baseline and SDR, IPW and g-computation use the same node check as the iterated mean, so they share the gap. That was read in the code, and T3 runs each of them.

**Ships**

1. **The refusal.** Before any learner, for every regimen with a policy node, at every visit with a categorical treatment through the last horizon. The fit is refused when, for some treatment history and level, the policy would have given the level to at least 10 units, and no unit that follows the policy has that history and that level (section 2.2).
2. **The warning.** The shipped warning on units at risk whose treatment is nearly impossible (`at_risk_positivity`, `sequential:952`) skips policy nodes. It gains them (section 2.4). It covers what the refusal leaves: a level that is rare but present, and a level that is missing only for some covariate values.

**Unchanged**

- The shipped refusal of a level that no follower received at the node (`_check_policy_arm_support`) stays as strict as it is: any positive probability is enough.
- Static arms and pure rules. They have the refusal of a regimen without followers and the shipped warning, and X347 owns what a rule with no events reports. Nothing here changes a fit without a policy node.
- `ParametricGFormula` skips these checks on purpose (`estimator:14679`): extrapolating by the model is its method.
- Odds tilts. Their density follows the observed treatment, so they do not ask for what nobody took.
- Continuous and mixed nodes. They have no cells to count. They are left out of the history, and the density-ratio diagnostics cover them.

**The refusal text.** `LongitudinalError`, the type of the shipped check:

> regimen 'late' asks for A2 = 1 at time 2 after the treatment history (A1 = 0). Of the 833 units that hold that history and still follow the regimen, it would give A2 = 1 to about 250, and none of them received it. The outcome model would have to guess the outcome there, and the interval would not show that. The policy is not supported by this sample. Ask only for horizons before time 2, or choose a policy that gives this level no probability after that history.

At a visit where the treatment only repeats an earlier decision, and the units with a level are all lost, the text says "none of the 276 units with A = 1 that are still at risk stays uncensored at time 2". Where every horizon is at or after the visit, as at visit 1, the advice on earlier horizons is left out.

## 2. Theory

The estimand, the influence curve and the remainder do not change. The row adds no estimator and no interval, so the linear-remainder question does not arise.

### 2.1 Why the interval cannot see it

The remainder is a sum over histories of (error of the outcome regression) times (error of the weight). It is small when the treatment model is right, provided each history that the policy uses has a positive chance in the data. For a history that nobody can have, no weight corrects the regression. The estimated influence curve sums residuals over units that hold a history. A history without units adds no residual, so its error moves the estimate and leaves the standard error alone.

### 2.2 The rule

Fix a visit $k$. Let $h$ be a treatment history before $k$ over the categorical visits, and $a$ a level at $k$. Rows of observation weight 0 are left out throughout.

- **Supply** $F(h,a)$: the units that follow the regimen through $k$, are uncensored there, and have $h$ and $a$.
- **Demand** $D(h,a)$: how many of the units at risk at $k$ that follow the regimen and hold $h$ the policy would give $a$. This is the sum of the policy's probability of $a$ over those units. At a rule node after a draw it counts the units the rule gives $a$. At a visit that repeats an earlier decision it counts the units that hold it.

The fit is refused when $F(h,a)=0$ and $D(h,a)\ge 10$ for some $(h,a)$.

**The hazard model with several treatment visits and no later covariates needs one more reading.** It evaluates the policy at every history, also for units that do not have it. In the case of the scope the policy gives the level only when $W=1$, and every unit that holds the history has $W=0$, so the sum above is 0. There a second demand is computed from the fit's own paths: the policy's average probability of $a$ after $h$, over all units at risk at $k$, times the number of units that hold $h$. The fit is refused when either demand reaches 10. That case gives 28.8.

**Why 10.** If the data gave $a$ after $h$ at a rate $r$ times lower than the policy, the chance of seeing nobody is at most $e^{-D/r}$. With $D=10$ and $r=3.3$ that is .05. So a refusal says, with 95% confidence, that the data give the level at less than a third of the policy's rate, and gives no unit to learn from. The simulations below chose between 5, 10, 20 and 30.

| harm: late start, share of the policy varied, hazard model, 150 samples each | demand | bias in standard errors | coverage of the risk |
| --- | --- | --- | --- |
| n = 300 | 1.1 | -.12 | .92 |
| | 6.5 | -.31 | .93 |
| | 22 | -.86 | .69 |
| | 43 | -1.64 | .37 |
| n = 1,000 | 1.1 | -.07 | .89 |
| | 6.4 | -.24 | .89 |
| | 21 | -.73 | .85 |
| | 43 | -1.44 | .69 |
| n = 4,000 | 6.4 | -.08 | .96 |
| | 21 | -.33 | .96 |
| | 43 | -.68 | .93 |
| | 64 | -1.04 | .82 |

| cost: every history is possible. Share of samples refused, averaged over three policies | at 5 | at 10 | at 20 | at 30 |
| --- | --- | --- | --- | --- |
| even treatment (each level near one half), up to 6 visits | 0 to .07 | 0 | 0 | 0 |
| even treatment, 10 visits | .08 to .60 | 0 to .01 | 0 | 0 |
| treatment seldom starts (chance near .12 at a visit), 4 visits, n = 200, 1,000 and 4,000 | .26, .04, 0 | .03, .02, 0 | 0, .01, 0 | 0, 0, 0 |
| the same, 6 visits | .38, .52, .35 | .03, .24, .05 | 0, .05, .01 | 0, 0, 0 |
| treatment almost never starts (near .05), 4 visits | .09, .48, .03 | .01, .24, .03 | .01, .02, .02 | 0, 0, .01 |
| the same, 6 visits | .12, .67, .62 | .01, .37, .44 | .01, .02, .23 | .01, 0, .09 |

At 20 or more the refusal lets through intervals that cover .69 to .85, and at 30 it lets through the case of the scope (28.8). At 5 it refuses many sound fits. At 10 the cost sits in panels with many visits where treatment seldom starts. In 600 fits of the .12 law with 4 visits and a wrong outcome model, 10 would be refused (1.7%), and all 10 intervals covered. With 6 visits all 300 fits already had their interval withheld by the shipped status for small cumulative probabilities (`truncated_cumulative_plugin`).

### 2.3 The whole sample, not each training fold

The check of the level at a node runs in every training complement, and stays so. The new check reads the whole sample once, in sample and cross-fitted alike. A history held by one or two units is often missing from a training fold. Those units still enter the pooled targeting step and the influence curve, so the interval is not blind to them. In 1,000 five-fold fits of sound laws with 4 visits, the check of the whole sample refuses 18. A check per fold would refuse 66 more, and the intervals of 62 of those 66 cover.

### 2.4 The warning

Today, at a label or rule node, the fit warns when more than 5% of the units at risk have a probability of the plan's treatment, or of staying uncensored, below a threshold ($\max(.01, 5/(\sqrt n \log n))$). At a policy node the same share is

$$\text{mean over the units at risk of } \sum_a q(a \mid H)\,1\{g(a \mid H) < \text{threshold}\},$$

which is the shipped share when $q$ puts all its mass on one level. The probabilities at every level are already kept (`Mechanism.treatment_observed`). The censoring share is the shipped one, read at the unit's own treatment. In the late-start case the share is .14 at visit 2 and .17 at visit 3, and it is the same when .2% or 1% of the eligible units start late, where the refusal may not fire. It is 0 when 15% do, and 0 in the registered laws `base` and `four`. Today all of these are silent.

A modified treatment policy at a categorical node takes the same formula, with $q$ the levels it sends the unit to. Continuous nodes and tilts stay skipped.

### 2.5 Alternatives rejected

| alternative | why not |
| --- | --- |
| check only that the level was received at the visit, on every path (the scope's least) | it passes the late-start case, the one that reads `supported`: the level was received, after another history |
| refuse at any positive demand | with 10 visits nearly every sample has some empty history |
| withhold the interval instead of refusing | the estimate itself is the learner's guess, and the shipped check of the same kind refuses. A refusal before any learner also needs no new status |
| compare the demand with the standard error after the fit | the same decision in practice, since a demand of 10 or more is almost always large against the standard error, at the price of a status, and of rules for contrasts and restricted means |
| read the fitted treatment probabilities only | they depend on the learner: a smooth learner gives a level that nobody took a comfortable probability. As a warning they are useful (2.4) |
| require support within covariate values too | cells of covariates are as fine as the data. That is the ordinary positivity question, and the warning carries it |

### 2.6 What stays open

- **A few units instead of none.** With 1% late starters the interval covers about .72 and is often not refused (28% of those samples are). The fit warns. The same holds for static arms today.
- **Many small missing histories.** Each can stay below 10 while their sum is large. This happens with many visits, and the refusal does not add them up: chance alone produces it (section 2.2).
- **Clusters.** The count reads units. When whole clusters take one treatment, 10 units can be one cluster, and the statement of 95% confidence does not hold. The refusal is still right that no unit informs the history.

## 2a. Four questions

1. **Can it work at all?** Yes. The [prototype](probes/proto.py) refuses all three cases of section 1 (demands 250, 28.8 and 276), and passes the late-start law when 15% start late (0). A check that knew which histories are impossible would refuse the same samples and pass none that this one refuses in error, beyond the cost shown in 2.2.
2. **Which routes reach the code?**

   | route | with the rule |
   | --- | --- |
   | hazard model, several visits, both algorithms | refused, both demands: T1, T2 |
   | hazard model with covariates after baseline | refused, first demand: T3 |
   | iterated mean, SDR, IPW, g-computation | refused, first demand: T3 |
   | mean outcome that is not survival, repeated outcomes | the same function: T3 |
   | one baseline treatment, censoring | refused at the visit where the level is lost: T4 |
   | rule node after a draw | refused: T5 |
   | modified policy at a categorical node | refused: T5 |
   | folds and repeats | one check of the whole sample: T6 |
   | rows of weight 0 | left out of both counts: T7 |
   | clusters | counted as units: 2.6 |
   | bootstrap, jackknife and replicate refits | the check reads the rows of the refit, and a refused refit counts as a failed one, as for the shipped check: T8 |
   | contrasts, bands, `rmst` | the whole fit is refused, so none is reached |
   | several regimens in one fit | one unsupported policy refuses the fit and is named, as today |
   | placebo and permutation refuters | they refit on changed data and take the check on it: T8 |
   | saved results | hold no new field; a replay refits nothing |
   | `msm=`, `SurvivalCTMLE`, separable effects, learned rules | no policy node: untouched, T9 |
   | `RieszLTMLE` | takes static arms and rules only: untouched |
   | unconverged fits | the check runs before any fit |

3. **Which input would break the rule?** Many visits with a treatment that seldom starts (2.2), a history with one to three units (2.6: with .2% late starters, 51 samples held one to ten such units and covered 0 to .27 by group. Another empty history refused 80 to 100% of them), a level missing for one covariate value only (the warning), and the scope's law, where the first demand is 0.
4. **What ends the row?** A registered study that would lose fits (section 5). None did in the count.

## 3. Code

1. **`_check_policy_history_support(data, plan, times, *, rows=None, counts=None, paths=None)`** in `sequential`, beside `_check_policy_arm_support` (`:3735`). It returns at once without `plan.has_policy`. Otherwise it goes through the categorical visits in time order, and through the held visits, and builds integer keys of the observed history with the previous visit's key and the arm. It reads `plan.masks(data)` for the units at risk and the followers, both with positive weight and in `rows`. Demand and supply come from `np.bincount`, so memory is linear in rows. The first pair that meets the rule raises. The constant is `POLICY_HISTORY_DEMAND: Final = 10.0`, with section 2.2 in its comment.
2. **The density at a node** comes from `plan.policy_at(time)` at a policy node, a one-hot of `plan.arm(time)` at a label or rule node, and the unit's own level at a held visit. An unattached tilt node ends the check of its regimen at that visit.
3. **The second demand** reads `PathSlots` (`hazard:2511`): `q`, `cells`, `observed_cells` and `owner` hold what it needs. With $m(h)$ the followers at risk that hold $h$ and $P(\cdot)$ the sum of `q` over the units at risk, it is $m(h)\,P(h,a)/P(h)$. The fit's preflight already builds the slots (`estimator:9200`), so they are passed on and not built again.
4. **Calls.** Once per fit from `_preflight` (`estimator:9266`), after `_preflight_followers`, for the first draw only, because it reads no split. `ParametricGFormula` keeps its skip. The fast bootstrap (`frequency:534`) promises to fail on exactly the draws that a refit fails on, so it calls the function once per draw with `counts`, the number of times each row was drawn, as weights of both sums.
5. **The warning.** `_skips_positivity` (`sequential:879`) keeps skipping continuous nodes and tilts. `_node_records` (`:1109`) computes the share of 2.4 from `mechanism.treatment_observed[time - 1]` and `fit.policy[time - 1]` at a policy node, and reads only the censoring share at a held visit. The rows at risk are those of `_hazard_rows` or `step.at_risk`. The message names "a treatment the plan draws there". `LongitudinalStageRow.share_at_risk_below_bound` fills for these nodes, and `assess()` reads it as it does for a rule. The hazard path must read the followers' observed history, as `treatment_observed` does.
6. **`_unpreviewed_checks`** (`estimator:9530`) lists the new function, and `test_planned_fits_parity.py` and `test_longitudinal_mixed_node_sites.py` gain its name.

## 4. Tests

Each has a mutation that must make it fail.

| test | content | mutation |
| --- | --- | --- |
| T1 | the late-start sample is refused at visit 2, before any learner (a learner that raises on fit). The message has the regimen, visit, history, level, demand and count, computed by hand. The same sample at horizon 1 alone fits, bit for bit as before | drop the call; check the level only |
| T2 | the scope's law is refused on the hazard model, with a demand of 28.8 by hand. The iterated mean of it fits, unchanged | drop the second demand |
| T3 | the late start on the hazard model with a later covariate, the iterated mean, SDR, IPW, g-computation, a mean outcome and a repeated outcome | drop the shared call |
| T4 | one baseline treatment, a level lost to censoring at visit 2: refused at horizon 2 on both models, fits at horizon 1 | read treatment visits only |
| T5 | a draw at visit 1, then the rule "treat if untreated before": refused. A modified policy that moves a level where nobody is: refused. A one-hot density and the rule it equals give the same outcome | skip rule nodes |
| T6 | a history held by one unit, demand 40: fits in sample and on five folds. Without the unit: refused in both, with no fold named | supply from the training rows |
| T7 | the late starters present with weight 0 only: refused, with the message of the sample without them. Only rows of weight 0 asked for the level: fits | drop either weight mask |
| T8 | a bootstrap draw, a jackknife refit and a replicate refit that lose the last unit of a history count as failed. The fast and the full bootstrap fail on the same draws, with a demand that passes 10 only through repeated rows | count distinct rows in the fast path |
| T9 | demand 9.9 passes and 10 is refused, on hand-made densities. Fits without a policy node, and fits whose histories all have units, are bit-identical to main | `>` for `>=`; a different constant |
| T10 | the warning: a policy that gives .3 to a level of probability .001 for half the units warns with a share of .15, by hand, on both models. A policy that is one-hot in all but one far-off row gives the rule's share. A policy that gives the rare level 0 is silent. Overlap is silent. A held visit reads censoring | keep the skip; read the observed arm's probability; drop $q$ from the sum |

**Shipped tests that change.** With the prototype on, 1,818 tests of the 34 modules that hold a policy pass, and three fail:

- `test_longitudinal_policy_plumbing.py::test_r11_is_checked_in_each_outer_training_fold` asserts that a policy fits in sample when one unit holds the level. The policy gives that level after every history, so 38.7 units ask for it after a history where nobody took it. The test holds the defect of this row. Its policy becomes one that draws the level only after the history of that unit.
- `test_hazard_multinode.py::test_mutation_slots_from_plan_values_miss` and `test_point_policy_mtp.py::test_a_held_node_that_is_a_policy_node_misses_the_truth` break the plan on purpose and expect a wrong estimate. The broken plan is now refused. Each switches the new check off, so that it still tests what it names.

## 5. Studies

**No new study.** The row shows no new interval. It removes fits and adds a warning.

**First step: finish the count.** Counted from the laws without fitting, 60 to 100 samples each at the registered size, no sample had a missing history at all, at any demand:

| study | samples |
| --- | --- |
| `hazard_multinode`: `base`, `four`, `onestep` | 60 each |
| `hazard_time_varying_multinode` | 60 |
| `stochastic_categorical_ltmle`, and its survival cells | 60, 100 |
| `band_t_reference_stochastic` | 60 |
| `longitudinal_mtp`, survival cells | 100 |

The implementer repeats it over every registered seed of these, and adds each other study whose fits hold a policy (`git grep` over `tests/studies` for `Stochastic(` and `ModifiedPolicy(`), the smaller sizes of the rate cells first. The table goes in `studies.md`.

| count in a study | reading |
| --- | --- |
| 0 | nothing changes: T9 |
| above 0 | the refused samples count against every registered margin. If none can turn, a row in `tests/canonical/recorded-before.md`. If one could, stop and tell the coordinator |

New warnings can enter a study's count of unexpected warnings. The count runs the share of 2.4 on 20 fits of each study too.

## 6. Plots and assessment

No new estimator, engine, target, option, status or support key. `KINDS` and the plot matrix gain nothing.

| operation | answer | shown by |
| --- | --- | --- |
| every plot, `summary()`, `contrast()`, bands, sensitivity | unchanged: a refused fit has no result, and a fit that passes is identical | T9 |
| `diagnostics.support()`, `assess()`, the overlap reading | the share fills at policy nodes, where it was empty | T10 |
| `refute()`, `validate()` | refits can be refused and count as failed refits | T8 |
| `planned_fits` | names the new check | parity test |

## 7. Docs

- `technical-reference/longitudinal-tmle.md`: "Known stochastic policies" (the rule, the number 10 and its reason, section 2.6), the hazard path's table (positivity row), and `:170` on `share_at_risk_below_bound` at policy nodes.
- `technical-reference/scope-and-refusals.md:51`, `architecture-invariants.md` where it lists the preflight checks, `user-guide/assessment.md:779` and `user-guide/survival.md:120`.
- The release note: some policies that fitted before are refused, and others warn.
- `python -m tests.docs_impact` for the rest. X355 has no roadmap entry to remove.

## 8. Order of work and dependencies

1. **Land X355 first, before X347.** X355 needs neither X337 nor X347, and X347 waits for X337. X355 is also the row that fixes a wrong interval reading `supported`.
2. **What X355 assumes of X347: nothing in code.** X347 puts weight masks inside `_require_regimen_followers` and `_check_policy_arm_support`. X355 edits neither and has its own mask. The two change neighbouring lines, so the later one takes main. X347's T5 (a stochastic regimen at its limit) must use samples without a missing history, which its one-visit laws are. If X347 lands first, nothing here changes but line numbers.
3. **No overlap with X347's rule cases.** A rule that assigns a treatment nobody took stays with X347 and the shipped warning, because X355 acts on regimens with a policy node only.
4. Steps: the count of section 5; code 1 to 4 with T1 to T9; the warning with T10; docs; implementation review; the independent review of the finished change; merge.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should static arms and pure rules take the refusal? | No. A static arm without followers is refused already. For a rule, the history is a function of the covariates, so a missing one is a positivity failure in the covariates, which the shipped warning names |
| 2. Should a rare history (one to three units) be refused too? | No. No clean line separates it from ordinary weights, and the warning names it |
