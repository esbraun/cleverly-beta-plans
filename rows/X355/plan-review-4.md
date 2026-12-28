# X355 plan review 4: the changes of rev 5

This review reads [plan.md](plan.md) rev 5 at commit `99d1e9d3`, and only what changed since rev 4. The library was read at `e5b8b2c1`. Numbers marked "own run" come from small scripts written for this review. The rest was read.

**Verdict: hold, for three points in the theory.** The new rule is the right one, and it closes both blockers of the challenge. But it takes the weights after their bounds, it treats every tilt visit alike, and its hazard paths read hazards that the fit does not use. In the first two cases a harmful interval is still shown while the treatment model is right. Each has a short repair. The rest is text and tests.

| # | finding | severity | one-line fix |
| --- | --- | --- | --- |
| 1 | With bounded weights $U$ is far below the real move, also with a correct treatment model | blocker, mostly with an explicit `g_bounds` | multiply the weight by `cumulative / cumulative_unbounded`, so that $U$ uses the raw weight |
| 2 | A tilt visit does not always add nothing: with declared probabilities, or a level that is empty by chance, $U=0$ and the estimate moves | blocker, narrow reach | count a declared tilt like a policy, and a fitted tilt by its net term $q_a(1-\delta_A/D)$ |
| 3 | On the hazard paths "the initial hazards of the fit" ignore cells that the library holds at an event for sure. $U$ can be .47 where the move is 0 | major | apply the held cells of `HazardInputs` before the survival, and test it on this route |
| 4 | No test has a bounded weight, a declared tilt or a held cell, and T5 fixes the fault of finding 2 as the expected result | major | add the three cases with the mutations below |
| 5 | The status says "histories that no unit in the sample has". The rule counts followers, so this can be false | minor | say "that no unit following the policy has" |
| 6 | `isotonic=True` averages horizons, but each horizon keeps its own $U$ | minor | average the shifts over the same block of horizons |
| 7 | With few holders $U$ varies much from sample to sample | minor | say so in 2.6 |
| 8 | Section 3 item 1 gives a function that cannot do item 2 | minor | pass the slots, the initial hazards and the held cells |
| 9 | Some leftovers in text | nit | see below |

## Findings

### 1. Bounded weights hide the missing mass

Section 2.2 uses the weight "that the fit itself uses, bounds and tilts included". The bound makes the weight smaller. The real move does not get smaller with it when the outcome regression of the earlier visit is flexible enough, because that regression passes the error on by itself. The weight matters only for the part that the targeting must correct.

Own run: the challenge's law, a correct treatment learner, five samples each, outcome model moved by .1 in the missing history. "Raw" is the same $U$ with the weight before its bound. The true share is .19.

| n, chance that $W=1$ is treated first, `g_bounds` | estimator, earlier regression | $U$ of the plan | raw $U$ | real move |
| --- | --- | --- | --- | --- |
| 2,000, .98, auto | `LTMLE`, either | .190 | .190 | .192, .193 |
| 2,000, .98, .1 | `LTMLE`, main effects | .032 | .190 | .054 |
| | `LTMLE`, with interaction | .032 | .190 | .191 |
| | `SDR`, with interaction | .032 | .190 | .191 |
| 2,000, .98, .2 | `LTMLE` and `SDR`, with interaction | .016 | .190 | .191 |
| 500, .98, auto | `LTMLE`, with interaction | .155 | .193 | .191 |
| 1,000, .99, auto | `LTMLE`, with interaction | .128 | .179 | .176 |

So $U$ is too small by a factor of six at a bound of .1, and by a factor of 12 at .2. The shipped truncation status does not close this. It needs more than 5% of the followers at a visit to be clipped, and here about 1% are. At .1 every fit reads `influence_curve`.

The harm, own run: 100 samples of 2,000, a bound of .1, and a policy that starts late with probability .25 where $W=1$ (true share .059). The rule shows 34 of 100 intervals. $\sigma$ is about .4, so all rows are inside the plan's tolerance.

| risk in the missing history above the rest | coverage of the 34 shown |
| --- | --- |
| 0 | .82 |
| .1 | .68 |
| .2 | .65 |
| .3 | .47 |
| .38 | .32 |

With the raw weight none of the 100 is shown (mean $B$ 2.8 in place of .55).

The plan names this as a limit in 2.2 and 2.6. That is not enough. The introduction and 2.1 promise the move "provided the treatment and censoring models are right", and they are right here. The repair is also cheap: `RegimenFit.cumulative_unbounded` and `cumulative` are both stored, for the steps and for the hazard weights.

**What the repair costs**, own runs:

- In 24 registered long-horizon fits (`S2`, `crossfit_overfitting:k5`, 12 draws, both arms) no weight is clipped and $U$ does not change.
- On the sound laws of the cost table (iterated mean, 10 samples per cell, treatment that seldom or almost never starts, n = 300 and 1,000) the newly withheld share goes from .23 to .29. Nearly all of the rise is at 4 and 5 visits with n = 1,000 where treatment almost never starts (.23 to .47 and .40 to .70). Cells with 3 visits do not change.
- With a main-effects regression the raw $U$ is larger than the move (.190 against .054). That is on the safe side.

A fit with `ratio_trim=` needs one sentence of its own. There `cumulative_unbounded` already holds the trimmed mechanism, so the raw weight must come from the untrimmed one, or the limit is stated.

### 2. A tilt visit can add to the move

The plan says that $\hat\pi$ of a missing level "is itself the error of the treatment model, since nobody has the level", and that $U=0$ "for every learner". Both are wrong when the level is possible and empty by chance. This is the case that the cost table is about.

**Declared probabilities.** At a tilt whose treatment probabilities are declared, `IPSI` has no mechanism term (`ipsi.py:417`, `time not in known`). So nothing cancels, and the prediction of the missing level enters with its full tilted probability.

Own run: 300 units, two visits, true probability .05 of treatment at visit 2 after A1 = 0. Tilts with odds .2 and then the odds below. The history (0, 1) is empty in 51 of 200 samples. The table has 12 of these. The treatment probabilities are the true ones in both columns.

| odds at visit 2 | probabilities | $U$ of the plan | real move | possible bias in standard errors |
| --- | --- | --- | --- | --- |
| 20 | declared | 0 | .183 | 3.0 |
| | from a learner that returns the truth | 0 | .087 | 1.4 |
| 5 | declared | 0 | .074 | 1.1 |
| | from a learner that returns the truth | 0 | .013 | .19 |

All of them read `influence_curve`. At milder odds of the first tilt (5 or 20 at both visits) the possible bias is at most .06, so the reach is narrow: a rare level that is tilted up strongly after a history that the first tilt makes common.

**Repair.** The plan's own formula gives the net term. At a tilt visit use, for a missing level $a$ and observed level $A$, $q_a\,(1-\delta_A/D)$ in place of $q_a$, averaged within the history before the absolute value. With declared probabilities use $q_a$. For two levels this is $\delta(\delta-1)\hat\pi^2/D^2$. It is 0 for the natural course with fitted probabilities, and about .089 for the second row of the table, where the move is .087. It should also cover the last row of the plan's tilt table (.0624), which the plan now leaves open. That row was not run here.

The exemption of the `IPSI` studies in section 5 then holds only after a check of their empty histories.

### 3. The hazard paths must use the held cells

Item 2 of section 3 takes the survival "from the initial hazards of the fit". When every unit at risk with a treatment history has the event at a visit, the library holds the hazard there at one (`HazardInputs.full`). The stored initial hazards do not have this. The hold is applied later, in the targeting.

Own run: 2,000 units, 1% untreated at visit 1, all of these with the event at visit 1, a strongly smoothed outcome learner. The stored no-event probability on those paths is .937.

| model | $U$ | $B$ | real move |
| --- | --- | --- | --- |
| hazard paths | .468 | 47.7 | 0 |
| iterated mean | 0 | 0 | 0 |

A sound interval is lost. T9 asks that such a history "adds nothing" but names no route, so an implementer who tests only the iterated mean does not see it. Cells held at zero (no event) need the same step, in the other direction.

**Repair.** Read `full` and `empty` with the cell keys, as the targeting does, before the product. Run the T9 case on both models with a smooth learner. The mutation is "read the raw hazards".

### 4. Tests

The mutations of T1 to T10 catch the faults that the challenge found. Those looked at closely:

- T2: the mean over the holders gives .011 for .19. The holders' survival gives .103 for .19. The weights in place of the paths give 0 for .18 on the scope's law.
- T5: a counted tilt visit gives .119 for 0 on the natural course.
- T8a: the marginal $U$ gives .015 for .076, and the extra derivative .076 for .467.

Three faults would pass every test:

| missing case | mutation that must fail |
| --- | --- |
| the challenge's law with `g_bounds=(.1, 1)` and an interaction in the earlier regression: $U$ near .19, against the move | the bounded weight |
| two tilts, the second with declared probabilities and an empty level: $U$ equals the move. The same with a learner that returns the truth | leave tilt visits out |
| all holders have the event, on the hazard paths, with a smooth learner: 0 | the raw initial hazards |

T5 now says "Tilts at every visit ... $U=0$" without a condition. It must say which plans, or it fixes finding 2 as correct.

### 5. The status text can be false

The rule asks whether a *follower* holds a history. A unit whose own covariates give its treatment no probability under the policy is not a follower.

Own run: the challenge's law, but the units with $W=0$ do start late, and the policy starts only $W=1$ late. 341 units hold the history (A1 = 0, A2 = 1), and none of them follows the policy. $U$ is .191 on the hazard model and .190 on the iterated mean, and the real moves are .183 and .190. So the rule is right to count it. The text "treatment histories that no unit in the sample has" is wrong there, and so is the warning. In 2a, question 3, "a level missing for one covariate value only" is then sometimes caught.

**Repair.** "that no unit following the policy has", in the status, the warning, the formula's explanation and 2.6. Add this law to T2, with the mutation "any unit" in place of "follower".

### 6. Isotonic curves

`_project_fits` (`estimator:4974`) replaces the levels of a block of horizons by their mean. A horizon with $U=0$ can then hold part of the level of a later horizon with $U>0$. The plan computes $U$ before the projection and keeps it, so that part is not counted. This was read and not run. It arises only where the curve decreases before the projection. Average the shifts $U\sigma$ over the same block, or state the limit.

### 7. Few holders make $U$ noisy

"Every sample of the challenge's law is now withheld" is right for that law. With a smaller share, $U$ follows the few units that hold the history before the missing one. Own run, automatic bound, true share .059, 100 samples each:

| n, chance that $W=1$ is treated first | shown | coverage of the shown, no extra risk |
| --- | --- | --- |
| 500, .98 | 24 | .92 |
| 1,000, .99 | 21 | .76 |

With the raw weight 19 and 13 are shown. The coverage of .76 comes with no error in the missing history at all, so it is the ordinary problem of a rare treatment, which the at-risk warning names. No new rule is needed. Section 2.6 should say that $U$ is itself uncertain when few units hold the history before.

### 8. What the function needs

`_unseen_history(data, plan, fit)` in item 1 cannot do item 2. `RegimenFit` holds no slots and no initial hazards. Both exist where the draw is built, and a replay has `draw.initial_hazards`. `path_slots(..., capped=False)` rebuilds the slots. The signature should name them, with the held cells.

### 9. Nits

- Section 4's list of five shipped tests was made with rev 4's $U$ and the cutoff $.5/\sqrt n$. Say so. The implementer reruns it anyway.
- Section 5 does not name `canonical_mtp_policy_variance`, which fits `LTMLE` and `SDR`, nor `mtp_pricing_censored` and `canonical_incremental_interventions`. The hook finds each one that reaches the longitudinal routes. Add them to a row.
- 2.6 lists bounded weights under "a wrong treatment or censoring model". They are a different thing (finding 1).

## Checked and found right

**Theory**

| case | result |
| --- | --- |
| the plan's numbers for the challenge's law, automatic bound | confirmed: .190 against .192 (`LTMLE`) and .191 (`SDR`) |
| the text against the tables of the check | $U$, real move and truth agree, also the tilts, the working model and the hazard variants |
| censoring, competing causes | the weight holds the censoring factor, and units with an event of any cause leave. One missing mass serves all causes. Read, not run |
| observation weights | enter once, by the average. `clever` does not hold them |
| a held visit | the history stays, and a loss by censoring is found at the visit where it happens |
| cross-fitting | the weights are out of fold, and holders are read from the whole sample. The two fit together |
| per-unit loading of a working model | right. `weighted_design` has no link derivative, and `projection.jacobian` has it |

**Code**

| claim | found |
| --- | --- |
| `fit.steps[k - 2].clever` | exists, in time order. It is the cumulative numerator over the bounded cumulative probability, without observation weights, and 0 for units that do not follow or are censored (`_clever_covariate`, `sequential:4534`) |
| the risk set | `at_risk(k)` is `following(k-1)` and no event at $k-1$, so each unit counted at $k$ has a weight from $k-1$ |
| `SDR`, IPW, g-computation, `IPSI` | each stores `steps` with `clever`, also where the estimate does not use it |
| `hazard_clever` | rows by visits, for a hazard fit with one or several treatment visits and with later covariates. No observation weights. 0 off the risk set |
| `fit.policy`, `PathSlots` | hold what the plan says. `q` has regimens by rows by slots |
| `with_precedent_status` and repeats | derived quantities of a repeated fit are computed in each draw and then combined, so each draw's own shift works |
| truncation replay, unprojected fits, `MSMRegimenFit.fits` | the four sets of fits are where the plan says |
| `estimator:6227`, `refit_withheld`, `make_estimate` | as described. The truncation status would get lost without the plan's repair |

**Section 5.** There is one stopping rule, and 2a refers to it. The list names every study module that builds a `Stochastic` or `Incremental` plan, by name or by group. No statement of rev 4 is left as a claim: `reach`, the holders' survival and "the same $U$ in every repeat" appear only as history or as mutations.

## Not checked

The test suite was not run. The tables on cost, harm and few clusters were not repeated. Working models with bounded weights, `ratio_trim=` and modified policies were read only.
