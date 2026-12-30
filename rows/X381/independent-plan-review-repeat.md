# X381 independent plan review, second round

Scripts and outputs: [evidence-review/repeat](evidence-review/repeat/). The report calls that folder `scratch`.

**Verdict — amend.** X381 rev 2 · **1 blocker, 4 majors, 1 minor.** The paired interval can still be wrong with both regressions correctly specified.

## Round one

| Issue | Status |
|---|---|
| Blocker 1, supported fit lost at unit 1 | **Closed** for the reported failure. No constant-shift pair lost support in my sweep. |
| Blocker 2, supported point at 1e-20 | **Closed** for opposite scores. A distinct rank failure remains for near copies. |
| Major 3, row order | **Closed** for the rank flip. Bitwise equality and an earlier validation check are separate issues below. |
| Major 4, line at extreme levels | **Closed** by the documented covariance limit and centring advice (§§2, 7). |
| Major 5, wrong-regression coverage | **Closed** by restricting the claim to the simulated laws and documenting the Jacobian condition. |
| Major 6, T8 | **Closed** for false rejection. The proposed omission still passes. |
| Major 7, study stop | **Not closed.** Missing results can survive the comparison. |

## Findings

### 1. Blocker — The fit can discard the paired direction

§§2, 3.2–6 · `plan.md:58–62,148–152` · `_pooled_targeting.py:63–70` · `effect_curves.py:2826` · High confidence

The two risk columns can each be within 4e-11 of the span while almost their entire difference is missing. The correction projects the new paired loading onto that same span. Scaling after targeting cannot recover the missing outcome variation.

`right.py` (`oldright.txt`, `newright.txt`) uses 40 seeds, 1,200 rows, three folds, randomized treatment and a logistic outcome model including the true interaction. Compare S = .15 + .25W with S ± 1e-11 according to whether |W| exceeds .5. I integrated the known law for truth. SEs and sampling SDs below are divided by 1e-11.

| Scale | Today supported / misses | Trial supported / misses | Trial mean SE / SD | Fixed mean SE / SD | Fixed misses |
|---|---:|---:|---:|---:|---:|
| Log ratio | 20 / 32 | 40 / 32 | .00238 / .01332 | .01433 / .01351 | 1 |
| Difference | 26 / 33 | 40 / 31 | .00963 / .05335 | .05685 / .05433 | 1 |

Counts are each out of 40, using plug-in limits across all statuses. With the interaction omitted, all ten trial intervals per scale miss and all read `supported` (`truth.py`, `oldtruth.txt`, `newtruth.txt`). The problem requires extremely close predictions. At 1e-6 the same ten draws had no errors over two SEs against conditional truth (`closecf.py`).

**Smallest fix tried.** For these near copies replace the second targeting column by the normalized difference of standardized scores on the difference scale, or the normalized paired loss loading on the log scale. This retained one more direction and gave the fixed results above. Check the paired equation and projection error in its own units after automatic cuts and fallback. Preserve both individual equations for unequal scores.

**The gains.** `sweep2.py` (`old.jsonl`, `new.jsonl`) gave six failures today and zero on trial, **574 gains and two losses** in 5,000 fits. `oracle.py` and `limits.py` (`neworacle.txt`, `newlimits.txt`, `wins.csv`, `check.csv`) compare trial limits with a one-step oracle using the true arm means and probability .5. The trial covered 547/574 versus 548/574 for the oracle. Selection makes these descriptive counts. All 19 gains with continuous noise 1e-11 covered a nearly zero truth, yet their SEs were .105–.252 of the population influence-curve SE, median .149. The fix gave .956–1.119, median 1.038. The other 555 ranged from .845 to 1.240. Aggregate coverage conceals the defect.

### 2. Major — The ordinary-fit gate needs an explicit rank comparison

§§2a.3–4 · `plan.md:132,143` · `sweep_compare.py:5–13` · High confidence in the moves, moderate in the intended gate

`moves.py` (`newmoves.txt`) found 429 constant shifts going from rank 5 to 6 with `reduced=0` on both versions. All exceed the 1e-6 SE point threshold. At seed 55, n=240, shift 3e-6, the supported slope moves from −.08674 to −.51154, or .392 trial SE. This affects close intercept updates. The comparator counts labels and redundant ranks but never tests this movement.

I separated comparisons by actual rank. Among 1,689 pairs with the full six directions on both sides, zero point changes exceed the gate (maximum 3.37e-7 SE), though 123 SE changes exceed it. Specify whether the gate covers points alone and requires both fits to be full. Report rank transitions separately. Counting the trial alone as full would trigger the stop.

### 3. Major — Zero-weight scores still affect in-sample detection

§§2a.3, 3.8 · `plan.md:137,154` · `study.py:7588–7591` · High confidence

`registry.py` (`oldregistry.txt`, `newregistry.txt`, seed 381) registers a curve, then exercises the external-score check. Both versions refuse the copy and accept it after changing only 100 excluded entries among 500. This inherited route needs a registered curve and zero weights. Comparing on positive weight refused both inputs. Keep all-row finiteness validation.

### 4. Major — T8 misses the stated mutation

§4 · `plan.md:173` · `test_score_units.py:127–137` · High confidence

`t8.py` (`oldt8.txt`, `newt8.txt`) rejects today's four extreme cases and passes all six trial cases, maximum scaled gap 3.60e-13. Solving only the one-step in raw coordinates also passes all six, maximum 3.55e-13 (`mutant.py`, `newmutant.txt`). This leaves scores with a large level relative to spread untested by T8. Add 1 + 1e-4 S on the difference scale. On the exact six-cell law `level.py` (`newlevel.txt`) gives 3.37e-11 correct versus .00399 raw at the unchanged 1e-8 gate.

### 5. Major — Missing replay rows retain committed values

§5 · `plan.md:195,213` · `replay_gates.py:10–13,24–26` · `bound_draws.py:46–55` · High confidence

`gate.py` (`oldgate.txt`, `newgate.txt`, seed 381) runs the comparison body with a synthetic two-cell summary. Both environments report zero changed verdicts for complete data, a failed fit, an omitted row and an omitted draw. Failures are printed and skipped. The left join validates only returned keys. Rejecting failures and requiring exact expected keys accepted only the complete case. Build that key set from the declared groups and caps. This affects interrupted or incomplete replays. I found no actual verdict flip.

**The bound argument is sound conditionally.** A first-attempt success stays accepted. A second-attempt success could now stop at one. The loop records the attempt number even if the SVD keeps fewer directions. Checking all 12 such draws plus any failures is sufficient to locate potential changes. The reported 11 equal results and repaired 977 are consistent with that argument. The helper compares estimates and SEs only. It also needs the failed record replaced before reading its span. A final verdict claim requires 977 in the gated input and verification of the verdict fields, including coverage and rejection. The supplied scripts alone do not establish that.

### 6. Minor — Row order does not preserve bits

§2a.3 · `plan.md:137` · `test_score_units.py:65–90` · High confidence

`mask.py` (`oldmask.txt`, `newmask.txt`) changed excluded scores to ±1e200. All six fits failed today and were bit-identical at fixed order on trial. Moving or shuffling rows changed 9–14 of 14 numbers by at most 9.48e-9 SE. Dropping 280 of 780 rows and refitting moved up to .00577 SE on both versions. No rank flip. Promise tolerance under reordering and distinguish refitting from changing masked scores.

## No finding and limits

- **Widest fallback.** `ordinary.py` and `ordsum.py` (`oldordinary.txt`, `newordinary.txt`, `oldordsum.txt`) tested 240 more fits at n=312, units .7, 1 and 1.4, offsets 1.6e-6 to .016. Supported counts rose from 230 to 239, failures fell from two to zero, no support was lost. The two sweep losses were binary copies with 1e-8 noise, seeds 22 and 165. Paired deciding counts fell from 47.12 and 46.20 to 38.16 and 39.27 (`loss.py`, `oldloss.txt`, `newloss.txt`). Only 165 changed rank.
- **Thresholds.** 1e-10 is inherited. Cauchy–Schwarz bounds the residual inner product for each column. Conversion to SEs is heuristic. The 1e-8 label is a policy choice. The 3e-3 bound fits observed rescaling up to 2.57 and draw 977. Neither is a general guarantee.
- **Paired algebra.** The constant cancels. With the direction retained, linear correction and undoing the column scaling preserve the estimand and first-order variance. `pairs.py` (`oldpairs.txt`, `newpairs.txt`) found agreement to ten decimal places in standardized points and relative curve differences for ties, group zeros, unequal units 1e14 and 1e-13, weights and clusters. Equal scores were refused. At n=864 the opposite-score point and SE ratios to unit one were 1 to nine decimals at 3e-17, 1e-20 and 7e-27. Today all six 1e-20 SEs were zero.
- **Limits.** The plan used an earlier baseline for paired comparisons. The original 594 keys and replay shards were unavailable. I could not verify that exact set or recompute the 49 verdicts. `tests/canonical/score_assessment/property-replicates.parquet` and `replicates.parquet` are marked S. No suite or registered study ran.

## Commands

From the workspace root, with the supplied interpreter, bytecode disabled, one BLAS/OpenMP thread and temporary files in `tmp`. `base` uses absolute `tmle/src`, `tmle` and `probes/fourth` on PYTHONPATH. `trial` prepends the patched copy's `src`. Runs were serial. `batch.py` writes one LF output per script with prefix `old` or `new`.

```
git -C plans rev-parse HEAD
git -C tmle rev-parse HEAD
git -C plans diff 563565cd 6959732b -- rows/X381/plan.md
git -C plans diff 6959732b HEAD -- rows/X381/plan.md
git -C tmle ls-files -t tests/canonical/score_assessment
New-Item -ItemType Directory scratch/new,scratch/new/tests
Copy-Item tmle/src scratch/new -Recurse
Copy-Item tmle/tests/unit scratch/new/tests -Recurse
Copy-Item tmle/tests/__init__.py scratch/new/tests
git -C scratch/new apply (Resolve-Path plans/rows/X381/probes/fourth/prototype.patch)
both   python scratch/sweep2.py
both   python scratch/batch.py gate registry t8 pairs mask ordinary
base   python scratch/batch.py ordsum
trial  python scratch/batch.py oracle limits moves mutant level
both   python scratch/batch.py loss
both   python scratch/batch.py close
both   python scratch/batch.py closecf
both   python scratch/batch.py truth
both   python scratch/batch.py right
```
