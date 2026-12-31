# X408 scope

**Problem.** When every follower of a regimen has an event by the last horizon, from two or more causes, no single cause is at a limit but their sum is 1. `incidence_total()` and a `contrast()` over the causes then show the total with a standard error near 0, and the interval misses every true total below 1. Reproduced on cleverly-tmle `32bbb935`: .999858 (6e-6) with the hazard model, 1 (6e-18) with the iterated mean. With the hazard model a static regimen keeps a larger standard error (.012 to .14 in 20 samples). A fit of any event on the same rows withholds the interval. The docs state the limit; nothing is repaired.

**Severity.** S3. Every such fit reads `experimental`.

**Where it comes from.** X350 built a rule and a prototype. It closed without a plan, for two reasons that stay on record:

1. Its final test (seed 20261231, run once) missed a limit: in 8 of 60 hazard fits a reported number moved by more than 1e-9 between main and the prototype. The six other limits held.
2. The independent reader of its second set of limits said no: main did differ from itself, but the new limits could pass without comparing anything and had lost part of the old check. That test was never run.

[x350/](x350/) keeps its limits, its stop and the independent reading with the scripts. `archive/closed/2026-12-31-X350.md` names the commit with every file, `probes/` included. Read the [reading](x350/independent-limits-reading.md) first.

## Start from this finding

The outcome tree of the test's hazard fits had no seed. `DecisionTreeClassifier` breaks ties at random, and in fits that do not converge a different tree ends in slightly different numbers. The reader fixed the seed and saw no gap in 60 samples. X350's thread checked it on 60 other samples, 43 of them full (seeds 770401 and 770402, cleverly-tmle `3896fb6b`, [output](evidence/seed_check.out)):

| compared | fits that moved by more than 1e-9 |
| --- | --- |
| main and main, tree without a seed | 8 of 60, by up to 1.3e-5 |
| main and main, tree seeded | 0 of 60, same bytes |
| main and prototype, tree seeded | 0 of 60, gap exactly 0 |

So the old limit of 1e-9 was right and the test was at fault. This is a check of the cause, not a pass of X350's test.

## Conditions

- Seed every learner. Keep the original limit of 1e-9 as an absolute gap.
- Use the reader's limit below, word for word.
- Its own plan and its own review, before any draw. The draws of X350 (20261231) and the seeds of its pilots and checks are used. Seed 20270101 was reserved for X350 and never drawn; choose a new one.
- X350's two reasons are not reopened.

### The reader's limit (section 4 of the reading)

`T2`, `final_library.py` and B1a to B1c are X350's: [common.py](evidence/common.py), [final_library.py](evidence/final_library.py), and B1a (the same fitted object with and without the record gives bit-identical numbers) and B1c (iterated mean: the gap is at most 1e-12 standard errors) from `limits-2.md`.

> 1. Keep the draw schedule. Set all three thread counts to 1, PYTHONHASHSEED=88001, np.random.seed(88002) before fitting and `outcome_learner=T2().set_params(random_state=88003)`. Require successful workers and comparators with unique files.
> 2. Require exactly one row per method, part and index in each run. Parts 0 and 1 each contain indices 0-199 for iterated mean and 0-29 for hazard. Verify identical inputs, plans, fullness and seen causes. Require both fits, matching convergence flags, 3JK cause and 3K any-event regimen estimates and all functions at `final_library.py:55-65`. Skip only seen for fewer than two seen causes and last visit for K=1. Refusal, error, empty required comparison or nonfinite required number fails.
> 3. Across every pair require identical reported inference, labels, degrees of freedom, variance and curve bytes including shape and dtype. Require absolute point and plugin-SE gaps <=1e-9 for every estimate and function. Retain B1c too, requiring exact equality at zero SE. Compare table totals always and public SEs when shown. Require unchanged function statuses, labels and table availability on non-full rows. Withholding requires explicit status and finite underlying plugin SE.
> 4. Retain B1a with independent pre-call snapshots and per-fit hook checks. Require records on full target risks. Compare point, variance and curve bytes on/off for all listed functions and the four probes. Permit only rule-authorized inference changes and implied display fields. No percentage allowance.

## The rule as X350 left it

At the last horizon all followers at risk have failed. A function of the estimates changes by A(j, s) when a follower fails of cause j at visit s, and by 0 when nobody fails. If the A of all pairs that the followers show are above 0, or all below 0, or all 0 while another A is not, the function gets `constant_node_plugin`. Otherwise nothing changes. The point estimate stays. Code: [prototype.patch](evidence/prototype.patch), on `3896fb6b`.

Coverage in full samples of a dynamic rule ([final_closed.py](evidence/final_closed.py), 24 cells of 2,000):

| interval | today | with the rule |
| --- | --- | --- |
| the total | .000 everywhere | withheld |
| the difference of two plans' totals | .905 to .957 | withheld |
| the restricted mean that reads the last horizon | .57 to .95; .88 or more from 600 people | withheld |
| its difference between plans | .92 to .96 | withheld |
| one cause, a difference of two causes, the chance to fail at the last visit | .82 to .96; .916 or more from 600 people | kept |

## Open points for the plan

- **Eric's choice:** lines two to four of the table lose intervals that often cover. The any-event fit withholds them too.
- The rule also withholds the hazard total of a static regimen, whose standard error is not near 0. Its coverage was not measured.
- The log probe in `final_library.py` crashes when the first two estimates are 0 (sample 26 of seed 770401). [seed_check.py](evidence/seed_check.py) uses log(1 + x) there. Under the reader's limit a crash fails the test, so repair the probe before the plan fixes it.
- The reader reversed the sign of every hazard influence curve and none of X350's limits noticed. The limit above compares curve bytes.
- X385 withholds by treatment level, for one cause. A level whose people all fail from several causes stays open in the total.
- Not tried: saved results, a replicate design, `IPSI` with several visits, the parametric g-formula.
- A search of `tests/studies` found no registered study that sums causes.
