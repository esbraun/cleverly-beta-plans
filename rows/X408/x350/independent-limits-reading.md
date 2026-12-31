# X350 independent reading of the test limits

Scripts and outputs: [independent-limits](independent-limits/). The report calls that folder `scratch`.

**Agree on question 1, disagree on question 2. Do not run the second test.** The first miss stands. Seed the outcome tree and keep the original absolute limit.

## 1. Main against main

Plans 4f99690d3e contains 82084473. Both library trees are at 3896fb6b. The patch passed a reverse application check. I ran copied probes in separate Python 3.13 processes with bytecode off, absolute source and tree first on PYTHONPATH, checking and printing `cleverly.__file__` relative to the workspace. OPENBLAS_NUM_THREADS, OMP_NUM_THREADS and MKL_NUM_THREADS were each 1 except for two diagnostic runs at 2.

`Run-Probe tmle a` and `Run-Probe tmle b` in `probe.ps1` each ran `run.py main hazard 88000 60 OUT`. I recovered `old.py` with `git show 98bc7f904a:rows/X350/probes/compare.py` and ran `old.py a b`, `spread.py a b` and `check.py a b`.

| Comparison | Over 1e-9 | Largest gap |
|---|---:|---:|
| Reported cause estimates or plugin SEs, absolute | 9/60 | .000171440 |
| Derived numbers, absolute | 9/60 | .000342794 |
| Reported cause results, SE units | 9/60 | .00522184 |
| Any-event results, SE units | 0/60 | 6.94e-15 |

The same nine rows failed, all among 17 full weighted unconverged cause fits. No status or label moved. The original comparator used **absolute** differences and included derived numbers except the table (`old.py:5-17`). The first test missed both categories in eight rows (`final-library-hazard.out:1-3`).

**Cause reproduced.** The data RNG is seeded but the tree is not (`common.py:8`, `final_library.py:41-52`, `estimator.py:9329-9332`). On row 0, `Tree-Probe tmle u1 1 1 88001 88002` and u2 fixed hash and global NumPy seeds at 88001 and 88002. Changing only TREE from 88003 to 88005 reproduced a .00116065 SE gap. In the equivalent estimator-seed trace, starting logits differed by at most 4.44e-16. Both walks hit 20 iterations with final relative scores .000156471 and .000166857. Repeating 88003, changing hash to 88004 or using two threads left that trace identical (`trace.ps1`, `effect.py`, `check.py u1 u2`). The solver starts from supplied hazards and uses finite differences and least squares. I found no timer or cross-sample warm start (`hazard.py:4130-4196,4267-4286,5692-5699`).

- `Run-Probe tmle c 60 1 88001 88002` and d gave byte-identical files. As third main, c departed on 5/51 rows where a and b agreed. Rotating the third run gave 1/47 and 2/47 (`check.py a b c`).
- With **only** TREE fixed at 88003, `Fixed-Probe tmle e`, `Fixed-Probe tmle f` and `Fixed-Probe patched g` gave zero numerical gaps on 60/60, including derived outputs. Main files were byte-identical. Both comparators passed (`fixed.py:51`, `check.py e f g`, `old.py e g`, `limit_b1.py hazard e f g`). One thread alone was insufficient.

## 2. New B1

- **B1a** hooks the actual ordinary record attachment. It checks ordered keys, pickled fields including point, variance and curve, then inference, support and reference_df. It reads both sides after return, so in-place changes can escape. It excludes small_sample_df, acceleration, bootstrap and design_status. Functions also omit support and reference_df. Identical missing values can pass (`prototype.patch:87-102,137-157`, `final_library.py:27-40`).
- It strips records and repeats sum, log of the first pair's sum, first minus last, sum of squares across CIF keys and one RMST. Without records it compares the object to itself. This misses several actual B2 calls, the table, transforms and MSM attachment. Only successful causes rows get exact. The any-event hook can feed the next row and the last goes unchecked (`final_library.py:51-73`, `prototype.patch:55-82,160-182`).
- **B1b** compares inference and support label for first-main regimen keys against prototype in both outcome families. Extra keys escape, absent keys can crash, convergence is ignored.
- **B1c/d** correctly apply 1e-12 and .02 to maximum absolute point or plugin-SE changes divided by first-main plugin SE, substituting 1 at zero. They omit curves and functions. NaN gaps and unequal failures score infinity. Equal failures and empty key sets score zero. Strict zip checks lengths only (`limit_b1.py:3-21`).
- **B1e** counts first-main versus prototype gaps above 1e-9 where the two mains agree within 1e-9. No minimum denominator. `limit_b1.py hazard one two one` passed 0/0. With `refusal refusal refusal` for either method, matched failures passed every applicable gate, including B1a 0/0 and B1e 0/1. Completely empty files eventually crash at max (`limit_b1.py:14-22`).

### Calibration

The cited samples are separate from the reserved draws. The .0085 maximum came from revisiting the failed 60. Seeds 77000-77003 gave 200 new samples, three dependent pairings and conditional counts 3/176, 3/176 and 10/183. Controls used 77011/77012. Neither cutoff has a documented prospective derivation (`stopped.md:20-24`, `spread.out:13-17`, `limits-2.md:14-43`, `controls.out:17-36`).

- For independent rows, B1d misses with probability 1-(1-p)^60 at per-row exceedance rate p. Even .001 gives 5.83%. Zero exceedances in 200 would give a one-sided 95% upper bound of 59.3% for at least one in 60 at a fixed cutoff. Selection after observation limits that interpretation. A fault crossing .02 on 1% of rows escapes B1d 54.7% of the time.
- At 53 eligible rows B1e allows five departures. Binomial miss probabilities at the observed rate extremes are .028% and 6.83%. At 49 rows the upper-rate result is 12.82%. At conditional departure rates 5%, 10%, 15% and 20%, pass chances at 53 are 95.18%, 56.08%, 17.38% and 3.22% (`chance.ps1`). These are individual gate scenarios. Changes confined to unstable rows below .02 can escape both gates regardless of frequency.

## 3. Independent faults

`faults.ps1`, `judge.ps1` and `snap.py` used separate source copies, seed 88000 rows 0-11 and tree 88003. Clean control passed with zero gap.

| Fault | Result |
|---|---|
| Add 1e-13 to recorded psi (`record/src/cleverly/longitudinal/estimator.py:6704`) | B1a alone caught all 9 full rows. Maximum 4.2e-12 SE |
| Add 1e-5 to second cause for first plan (`bias/src/cleverly/longitudinal/hazard.py:5973`) | B1e caught 12/12 and B1b 1/12. B1d passed at .00077 SE |
| Negate hazard influence curves (`flip/src/cleverly/longitudinal/hazard.py:5974`) | **No limit caught it.** All 234 curves reversed across 12 rows. Reported gap zero, B1e 0/12, no B2-B4 cases |

## 4. Stricter limit

1. Keep the draw schedule. Set all three thread counts to 1, PYTHONHASHSEED=88001, np.random.seed(88002) before fitting and `outcome_learner=T2().set_params(random_state=88003)`. Require successful workers and comparators with unique files.
2. Require exactly one row per method, part and index in each run. Parts 0 and 1 each contain indices 0-199 for iterated mean and 0-29 for hazard. Verify identical inputs, plans, fullness and seen causes. Require both fits, matching convergence flags, 3JK cause and 3K any-event regimen estimates and all functions at `final_library.py:55-65`. Skip only seen for fewer than two seen causes and last visit for K=1. Refusal, error, empty required comparison or nonfinite required number fails.
3. Across every pair require identical reported inference, labels, degrees of freedom, variance and curve bytes including shape and dtype. Require absolute point and plugin-SE gaps <=1e-9 for every estimate and function. Retain B1c too, requiring exact equality at zero SE. Compare table totals always and public SEs when shown. Require unchanged function statuses, labels and table availability on non-full rows. Withholding requires explicit status and finite underlying plugin SE.
4. Retain B1a with independent pre-call snapshots and per-fit hook checks. Require records on full target risks. Compare point, variance and curve bytes on/off for all listed functions and the four probes. Permit only rule-authorized inference changes and implied display fields. No percentage allowance.

## 5. Other changes and limits of review

A1-A3 retain .90, .80 and .05 across 24 cells of 2,000 full samples. Use exact counts because output rounds to three decimals. **B2 weakened** by dropping direct non-full numerical comparisons. B3/B4 lists remain, but shared refusals skip rows, errors can look withheld and absent table SE defaults to NaN (`limits.md:7-23`, `final_closed.py:3-12`, `compare.py:6-18`, `final_library.py:22-25,62`).

The base seed advances one day from 20261231. Part B appends 0/1 and shares draws across methods. Still 400 and 60 samples, now three runs, 2,760 fit attempts versus 1,840. Part B rows are archived. The original no-redraw rule gets one exception. Any miss closes the row. Script crashes still allow same-seed repair only. The launcher sets only OMP, starts up to four workers and can miss failures or reuse stale files (`limits-2.md:45-53`, `final.sh:3-8`, `final2.sh:3-10`).

I did not run the reserved draw, shell launcher, Part A or fresh iterated-mean fits. The trace isolates one mechanism without establishing every historical discrepancy or portability across numerical builds.
