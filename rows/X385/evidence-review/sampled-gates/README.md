# How a sampled gate is read

Rule by the independent reviewer, 2026-12-31, fixed before any result of the replay is read. It answers the question of the build: where the rule is only sampled, which committed rows are left out for a gate on bias or on SE over SD? `reduce_gates.py` takes it in before the reduction. The runs, their draws and seeds stay as they are.

**The number.** For a cell with N draws, x flags in the n screened ones and the one-sided 99% upper limit p of the share, k = ceil(p N), as now. This is safe for the count in the committed draws themselves: at 0 of 400 it gives 23 of 2,000, where drawing without replacement excludes more than 20.

## Step 1: the worst k draws

Any k draws may be the lost ones. A gate is closed when it holds in both readings.

- **As misses.** The k draws count as not covered, hits first. Estimates and standard errors stay, because the rule changes neither. So clauses on bias and SE read the committed value.
- **Left out.** Every clause is read after the k draws that are worst for it are removed, each clause with its own set. The study's own clause reads the remaining rows, with its own seed, interval and limits.

| clause | sets to remove | why this is the worst |
| --- | --- | --- |
| coverage, rejection | k hits; k misses | exact |
| bias interval, both ends | k neighbours in the sorted errors, the best place of all N-k+1 | exact: each end is convex in every kept error, so no kept error lies between two removed ones |
| SD largest; SD least | k neighbours in the sorted errors; the kept errors are neighbours | exact |
| mean SE over SD, least | the k draws with the largest se/S - m(e-mu)^2/((m-1)2v), with m = N-k and mu, v, S from the kept draws, repeated until the set stays | exact for the point ratio when the set stays |
| mean SE over SD, largest | the same with the k smallest, from 45 starts | the best set found; equal to the best of all subsets in 400 small cases |
| root mean square SE over SD | the same with se^2/S2 - m(e-mu)^2/((m-1)v), S2 the mean of se^2 | as above |
| rate over a ladder (S6) | per size the set for the largest or least SD, or mean SE, in the direction of the slope, both directions | exact for the point slope |
| displacement of two arms (S12) | the k largest and k smallest paired differences, over the largest SD of the positive arm | an outer bound |

The interval of an SE ratio is a bootstrap. It is read on the set that is worst for the point ratio. That is a fixed rule and not a proof for its ends.

[worst.py](worst.py) has all of these: `omit` for one cell and `linked` for S6 and S12. `omit` calls the clause's own `candidates` with no lost draw. [Tests](tests.out): against every subset of 400 small samples no bias or SD set is beaten, and no ratio set that stays. For the least ratio a set may cycle in very small samples. If no set stays, the gate goes to step 2.

**A trial on the committed rows, as if each cell had 0 flags of 400** ([table](worst-cases.csv), [linked](linked.csv)). It covers 920 sampled class B gates without the thin-node study:

| | gates |
| --- | ---: |
| closed by step 1 | 711 (641 by cell, 70 linked) |
| go to step 2 | 39, of which 37 fail on the SE ratio alone |
| have a reader of their own, not tried | 165 |
| red today | the rest |

## Step 2: find the draws

If step 1 does not close a gate, no guess is needed. **Fit all remaining registered draws of its stream once**, with the rule off, and read the flags. Then leave out exactly the flagged draws, or count exactly them as misses. The gate is closed if it holds in both readings.

- This only extends the screen of section 5, step 3. It is not a full fit under step 5.
- It stays inside the cap of 160 CPU-hours. For the 39 gates it costs about 42 at 1.1 seconds a fit, beside the 85 projected. Work from the cheapest stream up. A stream that no longer fits under the cap stays unresolved, with its price.
- A gate that fails here **could turn**. It stops for review, as before.

## The other readers

- **Paired gates** of `canonical-stratified-incremental-msm` and `incremental-interventions` (20): remove the same draws from both sides, with the bias sets on the paired difference. If the gate reads something else, use step 2.
- **`learned-regimen-fold-covariance`, `projection-thin-cells`, `replicate-thin-projections`, `working-model-few-events`** (145): run the study's own summary on the rows without each set, with the root-mean-square form where it reads that, the same draws removed from both arms of a pair, and k more withheld draws in a gate on their share. Step 2 would cost about 380 CPU-hours for them, so it is not open to them as a whole. What stays open is unresolved and is reported with its price.
- **A gate that is red on the committed rows** cannot lose its pass. Report it as red, with both readings, and do not stop for it. If one reading turns it green, say so. It stays red.
- Band controls keep the rule for [incomplete bands](../build-questions/README.md).

Nothing else changes. In particular no one may choose between the steps after seeing a result: step 1 runs for every gate, and step 2 runs for each gate that step 1 leaves open.
