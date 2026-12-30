# X382: independent review of plan rev 1

**Verdict: amend, then implement.** The rule is right. It should reach four more estimators, and it needs far less code than
the plan gives it. No second round is needed: the review of the finished change reads the amendments.

Read at plans `68008b04`, on cleverly-tmle main `fcae02df`. 0 blockers, 2 majors, 4 minors. Scripts and outputs are in
[evidence-review](evidence-review/README.md).

## The rule

Derived before reading the plan's own basis. The fit's population is dP_w = w dP / E[w]. A row with w = 0 has no mass in it,
adds nothing to the loss, the score or the curve w·D, and so cannot make a target vary. The test is therefore
"one value on the fitted rows with w > 0", and it needs no tolerance: scaling all weights by 1e-300 changes nothing, and a
follower of weight 1e-12 counts. The plan reaches the same rule. The plan's checks reproduce: `ordinary.py`, `check.py`
and `laws.py` give its numbers, on all 14 exposed draws of 200.

## Majors

**A1. The same silent interval stays on `SequentialIPW`, `SequentialGComputation` and `IPSI`.** The plan leaves them out as
"no regression" or "separate recursion". Their status is read from the same test, so they have the same fault.
With default settings on the plan's own 14 draws, and on 7 draws with a treatment at each visit (`routes.py`):

| estimator | risk and difference with the rows of weight 0 | the same rows deleted |
| --- | --- | --- |
| `SequentialIPW`, Hajek | shown, 21 of 21 | `constant_node_plugin`, 21 of 21 |
| `SequentialIPW`, Horvitz-Thompson | shown, 14 of 14 | `constant_node_plugin`, 14 of 14 |
| `SequentialGComputation` | shown, 21 of 21 | `constant_node_plugin`, 21 of 21 |
| `IPSI`, a fixed level against a tilt | shown, 7 of 7 | `constant_node_plugin`, 7 of 7 |

*Fix.* Apply the rule at `ipsi.py:442`, `baselines.py:666`, `:667`, `:672` and `riesz/longitudinal.py:502` too. For g-computation
the calls at `sequential.py:4260` and `:5310` are enough. With it every one of these fits agrees with deletion, and no point moves (`simple.py`).
Riesz refuses event curves and single folds, so I could not show the fault there. Change it for the shared rule, with a cross-fitted test.

**A2. The scope flag is not needed, and part of it breaks a library rule.** Section 2 item 1 and section 3 thread
`positive_nodes` through every shared helper and store a Boolean in `RegimenFit` and the replay recipe, all to keep working models as they are.
Only one call decides for them: the refusal at `msm.py:718`. I changed every other call and passed no flag (`simple.py`, `cost.py`):

- `LTMLE` and `SDR` working models on the 14 draws, at 1 and 5 folds: 56 of 56 fits bit-identical in coefficients, statuses, labels and curves.
- The same on 20 samples of a cost, two learners, one fold: 80 of 80 with the same status and a coefficient shift of 0.
- `LTMLE` and `SDR` per regimen: 42 of 42 agree with deletion. With positive weights every fit of every route is bit-identical.

The pooled fluctuation never takes the constant shortcut, and on these samples the learners already returned the same values as the shortcut. That is measured, not proved for every learner, hence minor 2.
Storing a default "for prior records", keeping "old bytes" and testing "old saved objects" is compatibility code, which cleverly-tmle's
`CLAUDE.md` forbids. A loaded result reads the new rule from `fit.obs_weights`, and the version warning covers the rest.

*Fix.* Leave `constant_target` as it is. Every caller passes `rows & (w > 0)`, with w the observation weights of that fit
(`fit.obs_weights` for a stored step), never the loss weights. The three shortcuts take w as an argument and use the same rows for the equality test.
`msm.py:718` keeps all fitted rows, with a comment that says why. `frequency.py:545` stays: it already reads present rows only.
Drop the flag, the stored field and their tests.

## Minors

1. **The working-model text gives the wrong cause.** The plan says that the `SDR` working model shows its interval because of the rows of weight 0.
   It shows the same interval, with the same status, when they are deleted (14 of 14). `project_sdr_cells` never reads the constant-node status.
   Correct section 1. [The follow-up row](../X401/scope.md) has the real cause.
2. **Tests.** Add: each route of A1; both regimens affected; a competing cause; both horizons; a cluster without weight; one follower of weight 1e-12 (`attack.py`, 36 of 36
   agree with deletion). For working models assert equal statuses and coefficients to 1e-12 on the masked samples, and bit for bit with positive weights.
   A mutation that applies the rule at `msm.py:718` must fail by losing the coefficients.
3. **Docs.** Add the pages of the sequential baselines and `IPSI` to section 7.
4. **Hidden loss.** Say in section 1 that `SequentialIPW`, `SequentialGComputation` and `IPSI` withhold as `SDR` does. Every such interval is
   one that the library withholds already when the user removes the rows.

## The working model: keep it as it is

I agree with leaving it, for two different reasons.

- `LTMLE`: the rule would turn 14 fits of 200 into a refusal and lose the reference's coefficient, which the constant visit does not touch.
- `SDR`: the rule changes nothing there, so there is nothing to gain. Its gap has no link to weights.

**The follow-up is X401, S3.** On samples without weights whose second visit has no event under one regimen, the shown `SDR` difference covers
251 of 263 (.954), 190 of 200 (.950) and 56 of 60. With rows of weight 0 it covers 169 of 171. All read `experimental`, none `supported`. So nobody is misled
by much, and [X385](../X385/plan.md) section 2.2 may already withhold most of them.

## Studies: none to rerun

The full checkout was available, so I checked the weights themselves, not the declarations. No committed row file stores the observation weights. I therefore took
every study module that passes `weights=` to a longitudinal or survival fit, and computed or bounded its smallest weight.

| studies | smallest weight |
| --- | --- |
| weighted `LTMLE`, weighted policies, `SDR` (inverse selection) | 1.11 |
| known sample weights (exponential) | above 0 |
| point survival, risks and curve (1 + W/2) | 1 |
| incremental tilts with dropout (1 + A + W/2) | 1 |
| clustered mass, 1 / cluster size | above 0 |
| structural nested means (lognormal) | above 0 |
| support cases (.5 + uniform) | .5, or above 0 after scaling by cluster |
| exact laws: Markov order, ratio trim, trim with hazards, several nodes, long horizon, node bounds | 7e-10 to 1e-3, none 0 |

`replicate_weight_ltmle` is the only one with weights of 0, in its refits. Its audit is complete: 526,400 property columns and 75,200 pilot columns, no decision moved.
I reran the totals, not the 948 CPU-seconds of replays. The routes that A1 adds have no refits with replicate weights, so A1 adds no study. 0 CPU-hours.

## Verified claims

| claim | verdict |
| --- | --- |
| 18 calls, and what each reads | right, except the reason for leaving out the routes of A1 |
| 14 of 200 draws exposed; `LTMLE` regains, `SDR` withholds | reproduced |
| a blanket rule at `msm.py:718` loses 28 coefficients | reproduced |
| X345's final-outcome check stays separate | right, it reads positive rows already |
| the supplement counts positive rows once per cluster | right (`sequential.py`, `boundary_loadings`) |
| nominal planning stays an upper bound | right |
| no rerun | right |

Not checked: the long replay of the replicate columns, and a cross-fitted Riesz fit.

## Order

1. **X353 first.** It is S1, its change is finished, and it rewrites `boundary_cells`, the function this row edits. The `LTMLE` intervals that X382 gives back then use X353's bound.
   After merging it, repeat the comparison with deletion.
2. **X382 next**, before X385 is built. X385 also waits for X353, reads positive weights already, and edits the same readers.
3. X380 and X366 touch other code. They land in any order.

The build can start now on main and take X353 before its pull request.

## Open questions of the plan

All three answers stand: no projection, no physical deletion, no new interval for `SDR`.
