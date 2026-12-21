# X54 plan review 7 (rev 7: sequential looks for S-l2 and S-l3, budgets, timing)

**Verdict: amend then implement.** The sequential rule controls the pass error at the threshold
(verified to 0.005 by integration and by exact binomial recursion). Five things must change before
step 6: the budgets, the interim boundary, the failure-bound component, the definition of the
bootstrap bounds, and how the committed record reproduces a locked verdict. Test 18, the
reporting of stopped estimates and the 5.6 timing guard also need amending. None of these changes
a law, a design or a gate of 5.0.

- Plans commit read: **`322dbabe94e7`** on branch `claude/project-thread-ndapxd` (rev 7 is
  `e885f5389a10` + `322dbabe94e7` on `a3f79c68`). The brief named `466bda09`, which does not exist
  in this clone (`git diff a3f79c68 466bda09` → `fatal: bad revision '466bda09'`). Local and
  remote `main` are still at `a3f79c68`, so rev 7 is unmerged. The diff I reviewed is
  `git diff a3f79c68 322dbabe -- rows/X54/`.
- cleverly-tmle read at `fbfcb1369` (`origin/main`), with `69f2ff1e7` (the plan base) for one
  timing check.
- Counts: **blocker 1, major 8, minor 5, nit 2.**

## Verified plan claims

| claim (plan line) | verdict |
| --- | --- |
| z for one-sided 0.0005 is 3.29; 0.0037 is z 2.678 (5.8, l.1709-1714) | verified: `norm.isf(0.0005)` 3.2905, `norm.isf(0.0037)` 2.6783 |
| final z 2.678 keeps the total pass error at the threshold at 0.005 over the five looks (l.1711-1714) | verified within MC error. Grid integration gives **2.676** (level 0.00373). At 2.678 the total is 0.00498, so 2.678 is conservative (nit n1) |
| with exact Clopper-Pearson bounds at each look, the G1 pass error at p = 0.90 stays ≤ 0.005 | verified: exact binomial recursion gives 0.004577 (fixed R = 8,000 alone: 0.00492) |
| adding the fail boundary leaves the pass error ≤ 0.005 (non-binding futility) | verified: 0.00498 with and without futility from 3,000 |
| intersection over components (all clear at one look) keeps each cell's error ≤ the single-component level, whatever the correlation | verified (an intersection-union test is conservative) |
| sup of the pass probability over inadequate cells is at the threshold | verified: the pass probability is monotone in drift (table under M1) |
| G1 at the adequacy boundary sits 8.5 SD above 0.90 at 8,000 and 5.2 SD at 3,000 (l.1729-1730) | verified: 0.025/√(0.925·0.075/8000) = 8.49; at 3,000, 5.20 |
| the sequential rule leaves the per-key sizing target met (l.1726-1734) | verified for G1: at 0.925 the sequential pass probability is 1.000000 (early fail 1e-17). The design test recomputes the rest |
| replay: 0.563 of the fixed-R CPU for the declared schedule; 0.598 for 1/2/4/8k (l.1735-1737) | reproduced on S-l1's committed data: 0.563 (seed 0), 0.558 (seed 1). **Does not transfer to S-l2** (M2) |
| replay: "0.51 if cells could fail at 1,000" (l.1738) | not reproduced: 0.533 for the declared schedule (minor m3) |
| replay robust to the licensing proxy and the lost-fit component | verified: true licensing 0.560, plus a lost-fit CP component 0.565 (against 0.564 for the proxy) |
| pruning saves 0.01 to 0.02 (l.1744) | verified: 0.550 against 0.563 |
| fits at `fbfcb1369` take 0.85 to 0.97 of the planning time, factor 0.90 (l.1526-1528) | **refuted**. Measured on one machine, `fbfcb1369` is 1.29 to 1.79 times slower than `69f2ff1e7` (B1) |
| budget arithmetic: 1,434 × 0.9 × 0.6 = 774, + 65 + 2 → 850, × 1.25 = 1,060; 3,344 × 0.9 × 0.6 = 1,806, + 150 → 1,960, × 1.25 = 2,450 | arithmetic verified; inputs wrong (B1, M2) |
| wall time: 850 / (8 × 4) ≈ 27 h, 1,960 / 32 ≈ 61 h (5.6) | arithmetic verified; inherits B1 and M2 |
| O-6's LTMLE label withholds no interval and moves no estimate, SE or draw (5.6) | verified for S-l2's rows: `sparse_arm_plugin` has `interval="shown"` (`_inference_status.py:1635-1668`). F5 gives the longitudinal row a label and no correction (F5 plan l.152). The study's `trigger` column records only withheld triggers (`few_cluster_floor.py:226`) |
| no M- or C-class audit fix on the LTMLE fit or its cluster interval path (5.6) | **wrong**. X238 (C) traces `inference/cluster.py` `_effective_on`, which sits behind `effective_clusters`, and LTMLE imports that function (M8). X184 (M) changed `survival/longitudinal.py` but is already in `fbfcb1369` (#1231) |
| looks are the first n draws of the fixed-R stream; a restart resumes from the 200-replicate checkpoints | consistent with 5.7; test 18 covers the resume |

## Findings

### B1 (blocker). The 0.90 speed factor is a cross-machine artifact, so the declared 850 / 1,960 CPU-h are unsupported

Evidence:
- 5.2 l.1526-1528 says that at `fbfcb1369` the subject fits in 0.97 to 0.85 of the planning time.
  The planning rates (review 2 D5: cross-fitted 0.060 / 0.086 s, in sample 0.037 / 0.048 s at 10 /
  39 clusters) were measured in an earlier session on another machine. `time_fits.py` measured
  today's code on today's machine, so the ratio confounds code with hardware.
- On one machine, with one BLAS thread and the same `time_fits.py` (subject unchanged between the
  commits except a df assertion: `git diff 69f2ff1e7 fbfcb1369 -- tests/studies/few_cluster_floor_ltmle.py`):

  | J, fit | `69f2ff1e7` (2 runs) | `fbfcb1369` (2 runs) | ratio |
  | --- | --- | --- | --- |
  | 10 cross-fitted | 0.0356, 0.0352 | 0.0589, 0.0571 | 1.64 |
  | 39 cross-fitted | 0.0533, 0.0547 | 0.0677, 0.0719 | 1.29 |
  | 10 in sample | 0.0184, 0.0165 | 0.0314, 0.0310 | 1.79 |
  | 39 in sample | 0.0246, 0.0225 | 0.0384, 0.0395 | 1.66 |

  Command (scratch, run from each checkout; the `69f2ff1e7` tree came from `git archive 69f2ff1e7 src tests`):
  `PYTHONPATH=$root/src:$root OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python -c "...exec(time_fits.py, argv base)"`.
  `cleverly.__file__` was printed and resolved to each tree's `src`.
- The same direction shows in S-l1's realized cost. Its runners recorded **901.3 CPU-h**
  (`property-timing.csv`, `cpu_seconds.sum()/3600`), against 581 planned from the same kind of
  rates (plan l.1393), a ratio of 1.55. Rev 6 had to re-declare it at 945.

Remediation:
- Price S-l2 and S-l3 from an absolute per-fit rate of the run commit, measured on the runner class
  (or this machine with a machine factor calibrated against S-l1's 901 CPU-h). Do not use a ratio
  of historical to current timings.
- Until the smoke measures it, use a factor of about 1.5. With M2's fraction, S-l2 is about
  1,434 × 1.5 × 0.77 ≈ 1,660 CPU-h plus a pilot of about 110, and S-l3 about
  3,344 × 1.5 × 0.60 ≈ 3,010 plus about 250.
- State the fixed-R comparison at the same rate: S-l2 ≈ 2,150 and S-l3 ≈ 5,020. Sequential looks
  still save about 22 % (S-l2, 1,770 against 2,260 with pilots) and 38 % (S-l3, 3,260 against 5,270), not the 44 % the progress note claims against the
  rev 6.1 figures.

### M1 (major). The interim boundary 3.29 loses power and admits more inadequate cells than an equally cheap 3.89 boundary

Evidence: grid integration of the five-look path for G1. Fail looks at 3,000 and 5,000 use the
interim z; the final z is recomputed for a total of 0.005:

| true coverage | fixed R = 8,000 pass | interim 3.29, final 2.676 | interim 3.89, final 2.584 |
| --- | --- | --- | --- |
| 0.895 | 0.000027 | **0.000126** (4.7×) | 0.000034 |
| 0.900 | 0.004998 | 0.005001 | 0.005003 |
| 0.905 | 0.1467 | 0.1320 | 0.1456 |
| 0.910 | 0.7086 | **0.6800** | 0.7067 |
| 0.915 | 0.9873 | 0.9841 | 0.9871 |

The saving of each boundary, from the S-l1 replay with true licensing and a lost-fit component:
**0.565 (3.29) against 0.589 (3.89)** (`replay2.py`). The plain replay gives 0.563 and 0.587
(seed 1: 0.558 and 0.582).

The 3.29 boundary keeps the error at the threshold. Below the threshold it passes inadequate cells
up to about 5 times as often as the fixed design. Between 0.90 and 0.915 it loses up to 3 points
of power, which means more chance raises of cells 5.0 calls "below the study's resolution". The
claim "without weakening them" (l.1694-1696) is therefore not true as stated. A boundary of the
O'Brien-Fleming type (interim 3.89, one-sided 0.00005) matches the fixed design's operating
characteristic to within 0.2 points for a 2.4-point smaller saving. By the project rule (best on
statistical merits), it is the better choice.

Remediation:
- Adopt interim 3.89 with a final z of 2.584 (level about 0.0049; pin it by integration).
- Keep the fail boundary at 3.29 from 3,000; it only lowers the pass error.
- Add the operating-characteristic table to 5.8 and to the evidence page.
- Use about 0.61 as the fraction for S-l3. For S-l2 see M2.

### M2 (major). The 0.60 fraction does not transfer from S-l1 to S-l2: S-l2's configurations feed about 5 times as many cells

Evidence:
- A configuration continues until its last gated cell is decided, so the fraction grows with the
  number of cells per configuration.
- S-l1 has 22,680 estimate cells over 3,342 configurations, **6.8 per configuration** (`replay2.py`).
- S-l2 has 156,096 cells (`diag/l-pilot/sizing_rev5.txt`) over 2 mechanisms × 30 designs × 2 size
  laws × (17 + 19 counts) = 4,320 configurations, **about 36 per configuration**.
- S-l3 has 67,392 cells over 12,096 configurations (× 3 links), 5.6 per configuration, like S-l1.
- The replay with S-l1's configurations merged to draw keys (**30.8 cells each**) gives
  **0.771** at 3.29 and 0.798 at 3.89. The 5.8 caveat ("S-l2 may hold more boundary cells") misses
  this effect. Correlation among the cells of one fit makes 0.77 an upper estimate, but nothing
  supports 0.60.

Remediation:
- Re-derive S-l2's fraction with cells per configuration at S-l2's count: either group the S-l1
  replay cells to S-l2's configuration size, or replay the S-l2 pilot moments once they exist.
- Budget S-l2 at about 0.77 until the pilot re-projects it.
- Optionally, reconsider the stopping unit. Splitting S-l2's fit is not possible (one fit per
  draw), so the honest move is the budget.

### M3 (major). The failure-bound "component" changes a registered rule and does not match the code's accounting

Evidence:
- 5.8 l.1704-1708 makes "the configuration's lost-fit share against the failure bound 0.01" a
  one-sided statistic with bounds at 0.0005 and 0.0037.
- The registered rule (5.0 l.1058-1059) is the failure accounting
  (`tests/studies/evidence/failures.py:1-30`). It applies a deterministic allowance
  `floor(bound * replicates)` and **every verdict leg must also pass with the failed values imputed
  over the unfavourable candidate set** (`few_cluster_point_estimands_properties.py:139-155`). That
  is not a test with an error level.
- Under rev 7's form, a configuration with a true lost share of 0.008 fails at 8,000 about half the
  time. The CP upper bound at 0.0037 is about 0.0107 > 0.01, against roughly 0.96 pass under the
  allowance. That is a new source of chance raises that 5.0's sizing (whose adequacy says nothing
  about losses) does not count.
- The other reading (run the accounting at each look's n) lets a configuration pass at 1,000 with
  ≤ 10 losses where the final allowance would fail. 5.8's "Code" bullet (l.1748, "runs the
  registered summary and verdict code on the rows so far") implies this reading, so the plan
  contradicts itself.
- With the lost-fit component modelled, the replay moves only 0.560 → 0.565, so cost is not the
  issue. Correctness is.

Remediation:
- Keep the registered accounting and say how it is read under looks. A pass at look k needs the
  accounting to pass at n_k with the imputation legs at the look's level. A configuration whose
  allowance is exhausted at any look is red from 3,000 on, and not before.
- Or, if the one-sided form is kept, declare it as a rule change: compute its effect on the sizing
  rule (a chance-raise term for configurations with a lost share of 0.005 to 0.01) and name it in
  5.0.
- Either way, test 18 gets a witness (M6).

### M4 (major). The bounds at 0.0005 and 0.0037 are undefined for the bootstrap components

Evidence:
- Clause 1's paired ratio and clause 2's SE ratio are percentile-bootstrap intervals
  (`few_cluster_floor.py:765-787`) with `bootstrap_replicates` 10,000 (`registry.py:37`).
- A one-sided 0.0005 percentile from 10,000 resamples rests on 5 resamples, and 0.0037 on 37. The
  bound's Monte Carlo error is then a material share of its distance to the threshold near the
  boundary.
- The Brownian calibration of 5.8 also assumes a normal statistic, which the percentile bound at
  that tail does not guarantee.
- 5.8 says only that each component "is a one-sided statistic".

Remediation:
- Declare the construction. Either use a normal bound from the bootstrap SE (consistent with the
  calibration, and cheap), or raise B so the 0.0005 tail holds at least 50 resamples (B ≥ 100,000)
  and budget the verdict-compute cost at every look for every open cell.
- Pin the choice in test 18.

### M5 (major). The committed record cannot reproduce a locked verdict, so the fast-suite check can pass for the wrong reason

Evidence:
- 5.8 l.1719-1724 keeps the draws added after a cell's deciding look "in the moments", and
  publishes figures at the deciding look.
- S-l1's `property-moments.parquet` has **2 blocks per cell** (block counts 22,680 / 22,680;
  `present` mean 3,999.5, min 97, max 7,900). That is too coarse to recompute a statistic at 1,000,
  2,000, 3,000 or 5,000.
- The fast suite recomputes verdicts from committed artifacts (CLAUDE.md). If S-l2 uses the same
  layout, the recomputation either reads the final-count moments (and contradicts the locked
  verdict) or must trust the stored `deciding look`. In that case a wrong lock (for example a pass
  recorded at 5,000 when 3,000 already failed) passes.
- Test 18's "decisions of a smoke key equal a recomputation from its rows" checks a smoke key, not
  the registered record.

Remediation:
- Store the moments per look block (boundaries at 1,000, 2,000, 3,000, 5,000 and 8,000, which are
  multiples of the 200-replicate checkpoints).
- Have the record test (S-l2's counterpart of `test_few_cluster_point_estimands_record.py`) replay
  the sequential rule over every look for every gated cell. Assert that the stored deciding look is
  the first look that decides and that the stored verdict and published figures equal that look's.
- Add the per-look blocks to 5.7's storage estimate.

### M6 (major). Test 18 cannot fail on several wrong implementations

Evidence:
- The two witnesses sit far from every boundary. Coverage 0.85 at 3,000 has z = −7.67, which
  fails at any level from 2 to 7. Coverage 0.95 is the nominal coverage of a calibrated estimate
  and passes at 1,000 with probability 0.997 at level 0.0005 (`P(pass at 1,000)` for p = 0.95
  below).
- These mutations survive the test:
  - final level 0.005 in place of 0.0037 (the test checks the pinned constant, not its use);
  - no verdict lock (re-reading at the final count);
  - a configuration stopped when *some* of its gated cells are decided;
  - a non-G1 component allowed to fail before 3,000;
  - a sign error in one half of G2's two one-sided tests;
  - clause 1 gated on unlicensed laws;
  - the failure-bound component (M3).
- CLAUDE.md "Scientific changes" asks for a nonzero witness that fails when the component is wrong.

Remediation: add deterministic witnesses on constructed per-look moments, not random draws:
- a cell whose final statistic lies between z 2.584/2.676 and 2.576 (passes the fixed rule, must
  read red);
- a cell that passes at 2,000 and whose 8,000 reading is red (must stay green: the lock);
- a configuration with one undecided cell (must continue, and its decided cells must not change);
- G2 at +0.30 and −0.30 SD (each half fails, from 3,000 only);
- a clause-1 failure on a licensed law and on an unlicensed one;
- a clause-2 failure at 2,000 (no fail before 3,000);
- a configuration at an exhausted loss allowance.

Make the 0.95 witness deterministic.

### M7 (major). Stopped estimates are biased by more than "slightly", and the plan publishes the worse figure

Evidence:
- For a cell that passes at the 1,000 look, the published coverage is E[ĉ | pass at 1,000]
  (exact binomial, CP at 0.0005):

  | true coverage | P(pass at 1,000) | bias | MC SE at 1,000 | MC SE at 8,000 |
  | --- | --- | --- | --- | --- |
  | 0.925 | 0.258 | **+0.0103** | 0.0083 | 0.0029 |
  | 0.930 | 0.482 | +0.0067 | 0.0081 | 0.0029 |
  | 0.950 | 0.997 | +0.0001 | 0.0069 | 0.0024 |

- At the adequacy boundary the published figure overstates coverage by 1.2 of its own Monte Carlo
  SE, and carries 2.8 times the SE of the fixed design's figure.
- 5.8 l.1721-1723 calls this "slightly biased toward the boundary it crossed". The direction is
  away from the threshold (beyond the boundary crossed), and the size is not stated.
- The plan already keeps the later draws a continuing configuration adds. A cell decided before
  its configuration stops has a figure on more draws, with a stopping time set mostly by other
  cells.

Remediation:
- Publish the verdict at the deciding look. Publish the figures at the configuration's final count
  where it exceeds the deciding look, labelled with both counts and their MC SE.
- State the selection bias with this table on the evidence page.
- Keep deciding-look figures only in the audit block.

### M8 (major). 5.6's timing argument misses X238 and the guard is conditional on facts not yet known

Evidence:
- The audit map lists X238 as C-class: "a variance change moves sampled-site studies"
  (`audit-map.md:44`). Its first step traces `inference/cluster.py` lines 1221-1259 at the audited
  source `e42b72ba`, which is `_effective_on` (l.1209-1267, behind `effective_clusters`):
  `git show e42b72ba…:src/cleverly/inference/cluster.py | grep -n '^def '`.
- LTMLE imports `effective_clusters`, `cluster_reference_df`, `influence_variance` and
  `cluster_inference_status` from that module (`longitudinal/estimator.py:195-203`).
- X187's scope also says "coordinate changes to shared variance code with X151", and the LTMLE
  interval calls `influence_variance(..., centring=...)` (`inference/cluster.py:196-252`).
- The guard (l.1832-1834) holds the declaration for F5 and X187 only "if either touches
  `inference/cluster.py`". It omits X238, and it cannot be evaluated while those rows are unmerged.
- If any of them moves the LTMLE df or variance after S-l2 or S-l3 has run, the consolidated replay
  catches it and the study is paid for twice, the outcome Eric ruled out (2026-12-20).

Remediation:
- Make the guard unconditional and complete. Declare S-l2 and S-l3 at a commit that holds every
  M- or C-class row whose diff touches a module LTMLE imports for its interval (`inference/cluster.py`,
  `inference/cluster_jackknife.py`, `longitudinal/estimator.py`): today X187, X238 (unless its
  plan picks the label remedy) and F5 0.2.12.
- Alternatively, before the long run, replay the three smoke keys bit-identically at each such row's
  merge commit.
- The pilots can still run now, as stated.
- Also record that X184 (M), which changed `survival/longitudinal.py`, is already in `fbfcb1369`.

### m1 (minor). At-cap pooled rerun under looks

5.8 l.1733-1734 applies the rerun to "cells red at the final look". A listed key's cell that fails
at the 3,000 or 5,000 look is then never rerun, and "pooled 16,000 draws" is undefined for a cell
whose first run stopped early.
Remediation: rerun any red of a listed key at whichever look it was decided. Pool the first run's
draws up to that look with the fresh 8,000. State that the two-stage bound stays ≤ 0.01
(Bonferroni over the two stages).

### m2 (minor). The independence caveat is not one-directional

5.8 l.1738-1739 says independent simulation "overstates how often a configuration continues".
Across cells that pass, positive association makes that true. Within a cell, G1 (needs high
coverage) and clause 2 (needs a low SE ratio) are negatively associated, so the joint pass at a
look is less likely than under independence.
Remediation: say the direction is unknown within a cell, or bound it by replaying S-l1 with paired
per-draw components from `property-replicates`.

### m3 (minor). Unreproduced replay figure

"0.51 if cells could fail at 1,000" (l.1738): the committed `replay_sl1.py` gives **0.533** for the
declared schedule with `minfail=1000` (`run(3.29,3.29,0,False,1000,[1000,2000,3000,5000,8000])`).
`replay_sl1.txt` does not contain the line.
Remediation: correct the figure and commit the output line.

### m4 (minor). The time-fit evidence does not carry its own caveat

`time_fits.txt` "ran beside the replay, so it reads high" (README l.12-14). The plan nevertheless
uses those figures (0.97 to 0.85).
Remediation: superseded by B1. Commit the quiet same-machine comparison instead.

### m5 (minor). Spot and cloud resumption covers fits but not decisions

Step 8 "each look checkpointed and pushed". A look's decision file (`property-looks.csv`) must be
written atomically with the checkpoint that carries the open set. Otherwise a preemption between
the two writes resumes with a stale open set.
Remediation: have test 18's resume witness kill the process between the decision write and the
checkpoint write.

### n1 (nit). Final z

The integration gives 2.676 (level 0.00373), not 2.678. The test that "pins it" will disagree with
the plan's text. Moot if M1 is adopted.

### n2 (nit). Revision header

The rev 7 header (l.3) dropped the change list that earlier revisions carried. Restore one line:
"rev 7: 5.2, 5.3, 5.6, 5.8, test 18, step 6/8".

## Appendix: commands and outputs

All scripts ran from `/tmp/x54-rev7-review` with the cleverly-tmle venv at `fbfcb1369` (scratch,
deleted after this review; the logic is below).

- **Boundaries and operating characteristic** (`bnd.py`): Armitage-McPherson-Rowe recursion on a
  0.002 grid of the B-scale, looks t = (1, 2, 3, 5, 8)/8, pass at Z ≥ c (interim) or z_fin
  (final), fail at Z ≤ −3.29 from 3,000. `brentq` for the z_fin total of 0.005.
  Output: `final z for total 0.005 (grid integration): 2.676 one-sided level 0.00373`;
  `total pass at threshold with final 2.678: 0.00498 ; with futility from 3000: 0.00498`, and the
  M1 table (`oc2.py 3.29`, `oc2.py 3.89`, the latter final 2.584, level 0.00488).
- **Exact CP** (`cp_exact.py`): binomial convolution over the looks at p = 0.90, pass when
  `beta.ppf(a, x, n−x+1) ≥ 0.90`. Output:
  `total pass, final 0.0037: 0.004577 final 0.005: 0.005933`; `fixed R=8000 CP 0.005 alone: 0.00492`.
- **Replay variants** (`replay2.py`): S-l1 `floor_cells` pairs, clause 1 from
  `pilot.clause_one_licensing`, lost share `failed_replicates/8000` simulated binomially with CP
  pass/fail at 0.01. Output: `estimate cells 22680 configs 3342 licensed-clause1 cells 11962`;
  `cells where proxy and licensing differ on clause 1: 3481`; `zp 3.29 no-lost 0.564`;
  `zl 3.29 no-lost 0.56`; `zl 3.29 lost-component 0.565`; `zl 3.89 lost-component 0.589`;
  `cells per config (family-level): 6.8 per draw key: 30.8`;
  `configs merged to draw key, cp 3.29 0.771`; `cp 3.89 0.798`.
  The committed `replay_sl1.py` with `cp` swapped: `3.29 0.563 seed1 0.558`, `3.89 0.587 seed1 0.582`;
  with `minfail`: `fails from 1000 0.533 prune 0.550`, `fails from 3000 0.563 prune 0.550`.
- **Stopped-estimate bias**: `n=1000; ok = beta.ppf(0.0005,x,n-x+1) >= 0.90;
  E[x/n | ok]` under `binom(n,p)`. Output for p = 0.925, 0.93, 0.935, 0.95: P(pass) 0.258, 0.482,
  0.722, 0.997; bias +0.0103, +0.0067, +0.0037, +0.0001.
- **S-l2 configurations**: 2 × 30 × 2 × (17 in-sample counts 6-20, 30, 39 + 19 cross-fitted
  counts 4-20, 30, 39) = 4,320; 156,096 / 4,320 = 36.1. S-l3: 2 × 28 × 2 × 36 × 3 = 12,096;
  67,392 / 12,096 = 5.6.
- **S-l1 realized CPU**: `pd.read_csv('tests/canonical/few_cluster_point_estimands/property-timing.csv').cpu_seconds.sum()/3600`
  → `901.3` (736 rows, 5,888,000 replicates).
- **Lost shares in S-l1**: cells with `failed_replicates > 0` 5.2 %; share > 0.005 in 0.71 %;
  max 0.0459.

## Remediation (rev 7.1, 2026-12-21)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| B1 | yes | 5.2, 5.3, 5.6 | factor 1.3 on the planning rates (S-l1's 1.55 realized, times about 0.85 from #1236's stored classifications); budgets S-l2 1,590, S-l3 2,870 CPU-h, fixed-R comparison stated; the smoke measures the runner rate |
| M1 | yes | 5.8 | interim 3.89, final 2.584, fail 3.29 from 3,000; operating-characteristic table added |
| M2 | yes | 5.2, 5.8 | S-l2 at 0.80 of fixed R, S-l3 at 0.61; pilot re-projects |
| M3 | yes | 5.8 | registered accounting at each look's n, imputation legs at the look's level, red from 3,000 |
| M4 | yes | 5.8, test 18 | normal bound on the log ratio from the bootstrap SE at every look |
| M5 | yes | 5.8 | per-look moment blocks; record test replays the looks |
| M6 | yes | test 18 | deterministic witnesses, one per named wrong implementation |
| M7 | yes | 5.8 | figures at the configuration's final count with both counts; bias table on the evidence page |
| M8 | yes | 5.6 | declare after X187, F5 0.2.12 and X238 (or its label remedy); a card to Eric if that wait passes a week |
| m1 | yes | 5.8 | rerun at whichever look decided, pooled with the fresh 8,000 |
| m2 | yes | 5.8 | direction within a cell stated as unknown |
| m3 | yes | 5.8, `diag/l-seq/replay_sl1.txt` | 0.533, output line committed |
| m4 | yes | `diag/l-seq/README.md` | the quiet same-machine comparison is this review's B1 table; `time_fits_cache.txt` adds the #1236 runs |
| m5 | yes | 5.8, test 18 | one atomic write; kill-between-writes witness |
| n1 | moot | | final z is now 2.584 |
| n2 | no | | guide/process.md "Revising a plan": the header carries only `Rev N, date` |
