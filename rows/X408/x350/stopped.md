# X350: the plan stopped at its own limit

2026-12-30, cleverly-tmle `3896fb6b`. There is no plan. The row closes with a documented limit: the first test missed B1, and the [independent reader](independent-limits-reading.md) said no to the second test, which was never run. Limits and result: [limits.md](limits.md). [limits-2.md](limits-2.md) corrects the account of the cause below: a converged fit without weights did not repeat itself either.

## The fault

It holds on today's main, for both survival models (repro.out (`probes/repro.out` in the X350 commit)). When every follower has failed by the last horizon, from two or more causes, `incidence_total()` and `contrast()` show the total with a standard error near 0: .999875 (5e-6) with the hazard model and 1 (6e-18) with the iterated mean. In 24 simulated cells the total's interval covered in none of 48,000 full samples. A fit of "any event" on the same rows withholds it.

- It reaches `SDR`, cross-fitting, repeats, weights, clusters, stochastic plans, static arms, and coefficients of a working model added over the causes. The IPW and g-computation baselines withhold every interval already.
- A static arm under the hazard model shows 1 (.977 to 1.023).
- Fullness can occur only at the last horizon: with a later horizon the fit is refused.
- All these fits read `experimental`. S3 stands.

## The rule that was tested

Each reported risk of a full regimen records what a follower adds to it who fails of cause j at visit s. A function of the estimates adds these records up with its slopes. It loses its interval (`constant_node_plugin`) when every failure that the followers show moves it the same way, since nobody then shows the value of a person without the event. The point estimate stays. On a working model the record is kept by term. The code is prototype.patch (`probes/prototype.patch` in the X350 commit).

## The missed limit

B1 said that no reported number may move by more than 1e-9 between main and the prototype. In 8 of 60 hazard fits one did. The other six limits hold.

**What the miss means**, found afterwards (diagnose.out (`probes/diagnose.out` in the X350 commit)). This is a diagnosis, not a second test. On the same 60 samples main differs from itself in 10 fits, by up to .0085 standard errors, and from the prototype in 9 fits, by up to the same .0085. No status or label moved. All these samples are full and have weights. The likely reason is that the hazard walk has no solution there and stops at its step limit, so rounding decides the last digits; that part is not tested. The prototype touches no fitted number. So the limit was probably wrong, not the rule. (Corrected by the reading: the limit was right; the test's outcome tree had no seed.) I wrote the limit from a pilot of 8 fits, where main repeated itself to 1e-16. That is my reading of my own miss, and the limits allow neither an amendment nor a second draw.

**A finding of its own:** main's hazard fit does not repeat itself to better than .0085 standard errors in such samples.

## What the rule would cost

Coverage in full samples (final-closed.out (`probes/final-closed.out` in the X350 commit)); 2,000 samples a cell, standard error about .005.

| interval | today | with the rule |
| --- | --- | --- |
| the total | .000 everywhere | withheld |
| the difference of two plans' totals | .905 to .957 | withheld |
| the restricted mean that reads the last horizon | .57 to .95; .88 or more from 600 people | withheld |
| its difference between plans | .92 to .96 | withheld |
| one cause, a difference of two causes, the chance to fail at the last visit | .82 to .96; .916 or more from 600 people | kept |

The any-event fit withholds the first four as well. A sum with weights 1 and .9 over the causes covers .00 to .91 and is withheld. A rule that asks only for equal weights would show it.

## Hardest inputs

1. Weights 1 and .9: above.
2. The restricted mean with 100 people and a first hazard of .7: .57.
3. A working model with one term per plan: the sum over the causes read 1.000 (.9993 to 1.0007) today.

## Studies

A search of `tests/studies` finds no registered study that sums causes or calls `contrast()` on a fit with several causes, so none should move. This was a search, not a count on committed rows.

## If the row goes on

- State B1 against main's own spread, and run the whole test once more on fresh draws.
- Ask Eric about the second to fourth lines of the table: these intervals often cover.
- [X385](../../X385/plan.md) withholds by treatment level, for one cause. A level whose people all fail from several causes stays open in the total.
- Not tried: saved results, a replicate design, `IPSI` with several visits, the parametric g-formula (it refused the sample).
