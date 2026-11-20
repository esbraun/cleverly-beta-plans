# X106 J2d design review, second pass: the retention guard (plan rev 9)

Stage: plan review before implementation (independent reviewer, 2026-11-19). Reviewed: "Rev 9: J2d,
the retention guard, revised" (`comparison-plan.md:1312-1488`) on top of "Rev 8" (`:912-1208`);
the first review (`design-review-j2d.md`, 14 findings); X106 `plan.md` 2.1 and 3.10; the evidence
in `evidence/2026-11-19-j2d/rev9/` (scripts, JSONL, `fit.out`, `packet.out`, `constants.json`,
`witness-probe.jsonl`, `git log`); the scaffold on `claude/x106-part-j2d` (`a4ac5ab`,
`/tmp/claude-0/wt_j2d`) and its frozen copy `/tmp/claude-0/wt_j2d_grid`. A READY here permits
implementation. It accepts no memory claim.

## Verdict: REVISE

Counts: **major 2, should 6, minor 4.**

Rev 9 resolves the substance of the first review. The `R p`, `T p` and policy-path terms, the
J2g removal of the `(n, T, K)` array, the fold-unit worker term, the replicate skip, joblib's
worker count and the separable family all hold up. None of my in-range probes off the grid fell
below the peak once margined. The lowest was 1.237. Two problems still block implementation.
First, the guard builds the full `n × p` history design to read its width, so it allocates about
a quarter of its own prediction before it checks anything (finding 1). Second, the worker share
`w` was measured only at 3 folds, the default is 10, and the measured margin is already thin
(finding 2). Both fixes are narrow, and neither needs a refit of the draw constants.

## How the checks were made

Probes used the evidence modules unchanged (`cases.build`, `constants.json` loaded into
`_memory_guard.CONSTANTS`, family remapped for separable fits as `fit.py` does), with
`PYTHONPATH=/tmp/claude-0/wt_j2d_grid/src`, threads at 1, one core (`taskset -c 3`), and one
warm-up fit per estimator. Each fit ran under a fresh `tracemalloc.start()` after `gc.collect()`.
The scripts are in `/tmp/claude-0/-home-user/6775bede-638d-5e80-a1dc-518b3a268ed8/scratchpad/j2d9/`:
`probe.py` and `p3.out` for the fits, and `hd.py` for the width cost. The worker arithmetic below
re-evaluates `predicted_bytes` on `workers-100k.jsonl`, using counts taken from the grid's twin
cells and the plan's `w` values.

| probe (n) | in stated range? | traced peak | margined draw / peak |
| --- | --- | ---: | ---: |
| LTMLE survival T 4, R 4, F 3, H 4, GLM vs least squares (20k) | yes | 55.8 / 55.8 MiB | 1.688 / 1.688 |
| SDR survival, same, GLM vs least squares (20k) | yes | 141.4 / 141.4 MiB | 1.254 / 1.254 |
| IPSI survival T 12, R 4, F 3, H 12 (5k) | yes (joint corner) | 240.3 MiB | **1.243** |
| same (20k) | yes | 956.4 MiB | **1.247** |
| IPSI survival T 12, R 4, **F 10, J 3**, H 12 (5k) | yes (joint corner) | 710.2 MiB | **1.246** |
| LTMLE survival T 8, R 4, J 3, H 8, least squares (5k) | yes | 93.7 MiB | 1.389 |
| SDR survival, same (5k) | yes | 312.3 MiB | 1.255 |
| LTMLE survival T 8, R 4, H 8, censored, least squares (5k) | censoring not in table | 38.3 MiB | 1.389 |
| SDR survival, same, censored (5k) | censoring not in table | 116.4 MiB | **1.237** |
| SDR end of study T 6, R 3, F 5 (10k, off-grid on every axis) | yes | 49.7 MiB | 1.319 |
| MTP T 8, R 4, F 10, default B (35) (5k) | yes | 87.6 MiB | 1.512 |
| SDR MTP T 8, R 4, F 3, default B (5k) | yes | 113.7 MiB | 1.310 |
| hazard backward T 8, R 4, F 3, H 8 (5k; the grid skipped this shape) | yes | 47.6 MiB | 1.415 |
| LTMLE/SDR T 12 with R 4 or 8; hazard path T 12, R 4 | n/a | the fixture refuses (no unit followed `first`/`always` to node 12) | |

The probes cost about 10 minutes on one core. No grid was rerun.

## Findings

1. **major: the width count builds the full history design. The guard allocates and spends time
   in proportion to `n · p` before it refuses.**
   Evidence: `fit_counts` reads the width as
   `data.history_design(n_times, include_current=True).shape[1]` (`_memory_guard.py:287`).
   `history_design` (`data.py:3469`) column-stacks a fresh float matrix, and nothing caches it. On
   `ltmle_eos` with T 8, P 128 and width 143 (`hd.py`):

   | n | `history_design` time | traced bytes | whole `fit_counts` | guard prediction |
   | ---: | ---: | ---: | ---: | ---: |
   | 100,000 | 596 ms | 270 MiB | 576 ms | 964 MiB |
   | 400,000 | 2,219 ms | 1,082 MiB | 2,150 ms | 3,855 MiB |

   The guard therefore allocates about 28 per cent of its own prediction before it checks, which
   breaks mode G's "refuses an infeasible request before allocating" (`plan.md:84-85`). It is also
   about 500 times over the cost limit the plan keeps from rev 8 ("a few dozen multiplications",
   1 ms median at 100k, `comparison-plan.md:1186-1188`, restated at `:1484-1486`). Rev 9 row 11
   defines the width as "the widest history design the prepared panel builds" (`:1335`), which
   reads as permission to build it. The traced grid peaks are probably not moved, because the
   matrix is freed before the fit's peak, so no refit is needed.
   Required: define the width in the plan as arithmetic over the panel's block sizes (window
   covariates, then for each decision node in the window the binary/continuous columns, `K − 1`
   per categorical node, and the mixed-node components), equal to the built width. Add a
   fast-suite witness that the arithmetic width equals `history_design(...).shape[1]` on binary,
   categorical, mixed, continuous, `markov_order` and held-node panels. Add a second witness that
   `fit_counts` allocates less than a fixed small number of traced bytes (for example 64 KiB) at
   n = 100,000. Keep the 1 ms cost check in the packet.

2. **major: the worker share `w` was measured only at 3 folds. The default is 10, and the measured
   margin is already thin.**
   Evidence: every `workers-100k.jsonl` row without a bootstrap is F 3 (`workers.py:50-54`), and
   at F 3 a fit never runs more than 3 fold workers, so j 4 measures 3. Each fold worker trains on
   `(F − 1)/F` of the units. That is 0.67 n at F 3 and 0.90 n at the default `n_folds=10`, so a
   per-worker footprint that scales with its training rows is about 1.35 times larger at F 10.
   Re-evaluating `predicted_bytes` with the plan's `w` against parent traced peak plus the sum of
   worker RSS gives these margins:

   | fit (100k, F 3) | j 1 | j 2 | j 4 |
   | --- | ---: | ---: | ---: |
   | SDR T 8, R 2 | 1.29 | 1.23 | 1.11 |
   | IPSI T 8, R 2 | 1.33 | 1.28 | 1.19 |

   With parent RSS in place of parent traced, SDR at j 4 is `1545 / (431 + 949) = 1.12`. If the
   footprint scales 1.35 times, IPSI's `w` goes from 0.80 to about 1.08 and SDR's from 0.67 to
   about 0.90, and `min(j, F) · w · draw` under-counts at F 10 with j ≥ 4. The F 10 bootstrap
   row (`ltmle_eos T4 F10 boot2`) does not measure this. Its worker peak is the replicate phase,
   at 0.61 of a draw. The calibrated-range table claims F ≤ 10 for every family (`:1400-1406`),
   and the worker term is part of the prediction those ranges describe. This is the same reason
   the first review asked for F 10 draw cells (finding 4b).
   Required: run `workers.py` with F 10 at j 2 and 4 (at 20k if 100k is too slow) for `ltmle`,
   `sdr`, `ipsi` and `ltmle_continuous`, and for one hazard family. Take `w` as the larger of the
   F 3 and F 10 figures, or as a stated function of `(F − 1)/F`. State in the plan that the
   worker evidence is j ≤ 4 on a 4-core machine, and that at larger j the term is an
   extrapolation in j (linear by construction, which is conservative only while workers do not
   share pages).

3. **should: MARGIN 1.25 is below the largest measured RSS-to-traced ratio, and the cell that
   shows it is not a binding cell.**
   Evidence: in `packet.out`, cold RSS over traced is 1.32 for MTP at 20k, at both thread
   settings. The plan (`:1418-1420`) says the LP's slack covers it, and at that cell it does
   (margined draw / RSS 1.35, so margined draw / traced is about 1.78). The `ltmle_continuous`
   family has binding cells at 20k (minimum 1.25 in `fit.out`), though. At such a cell an RSS
   ratio of 1.32 gives margined draw / RSS = 1.25 / 1.32 = 0.95. Every RSS cell in `rss.py` was
   picked before the fit, so none was chosen as a binding cell. LTMLE has no 20k RSS row ("refused
   no traced twin"), and `hazard_separable` has none at all. The text "moved no cell by more than
   0.01" is wrong for `hz_path` at 20k (1.13 at threads 1, 1.15 at the default).
   Required: run `rss.py` on one binding cell per family, meaning a cell whose `fit.out` ratio is
   1.25, at 20k: at least `ltmle_continuous`, `sdr_continuous`, `ltmle` and `hazard_separable`.
   Either show margined draw ≥ RSS there, or raise MARGIN to cover the largest ratio plus drift.
   Correct the threading sentence.

4. **should: `k = 3.5` is not an upper bound on over-prediction once j > 1, but the refusal states
   it unconditionally.**
   Evidence: `k` was derived from one-worker ratios only (`:1423-1424`). At j > 1 the formula
   counts the parent as `repeats · draw`, but the parent's traced peak is about half the
   one-worker figure for MTP and for a bootstrap (`packet.out`: parent j/1 0.51 to 0.53). A
   parallel replicate is counted as `draw + panel`, while the measurement is 0.61 to 0.62 of a
   draw. On the measured rows, predicted over (parent traced + worker RSS) is already 2.20 for MTP
   at j 2. Multiply that by the LP's own slack, which reaches 3.05 among fitted `sdr_continuous`
   cells and 2.0 among `ltmle_continuous`, and the over-prediction exceeds 3.5. For example, a
   3.05 cell with a 4-replicate parallel bootstrap predicts about 5.6 times its peak. The refusal
   text ("may exceed the true peak by up to a factor of 3.5", `utils/memory.py` via `check_fit`)
   is then false. Repo rule: keep every statistical claim accurate.
   Required: either derive `k` per phase (one worker, fold workers, parallel bootstrap) from the
   measured rows times each family's largest fitted slack, and state the largest; or keep 3.5 for
   one worker and make the refusal say that at `n_jobs > 1` the factor can be larger. Bringing the
   bootstrap term down to the measured share would also tighten it. That is optional, because it
   is the conservative direction.

5. **should: the in-range criterion is applied unevenly, the table is a box over axes that were
   extended one at a time, and censoring is missing from it.**
   Evidence: (a) The R 8 path fit is ruled out because its margined ratio, 1.13, means the draw is
   below the peak (`:1393-1394`). By the same test, the SDR censored cells (1.23 at 20k in
   `fit.out`) and my IPSI T 12, R 4 joint corners (1.243 to 1.247) also have draw < peak, yet
   censoring is "checked" and IPSI T ≤ 12 × R ≤ 4 sits inside the table. (b) The table rows are
   products. `ltmle, sdr: T ≤ 12, R ≤ 8, J ≤ 3, F ≤ 10, p ≤ 143` combines axes that were each
   extended at one point (`ext` in `grid.py`: T 12 only at R 2, F 3, J 1, P 2; R 8 only at T 4;
   J 3 only at T 4, R 2; SDR R 8 only at end of study). `hazard_backward: T ≤ 8, R ≤ 8` includes
   T 8 × R 4 to 8, which the grid skipped (`grid.py` `if T == 8 and R == 4: continue`). My probe
   of T 8, R 4 passed at 1.415, but T 8 × R 8 is unmeasured. Most T 12 and six-level checks for
   LTMLE and SDR are least-squares refits (`refit-5000.jsonl`, `refit-20000.jsonl`). That is
   acceptable, because the GLM and least-squares peaks were identical in my probe, but the plan
   should say so. (c) Censoring has no count, and it was checked only at T 4, R 2 (and by me at
   T 8, R 4).
   Required: state one in-range rule, either "draw ≥ traced peak" or "margined ≥ peak", and apply
   it to every checked cell. Mark the axes that were extended only at one point as such, for
   example a footnote that T 12, R 8 and J 3 were each checked at the base of the other axes and
   that joint corners are an extrapolation. Alternatively, add two or three joint-corner cells
   (IPSI T 12, R 4, F 10, J 3 already exists; add `hazard_backward` T 8, R 8 and an SDR survival
   R 8 cell). Add censoring to the table with its checked shapes.

6. **should: the separable family is not in product code, so "the grid records exactly those
   counts" does not hold for it.**
   Evidence: `fit_counts` never returns `hazard_separable` (`_memory_guard.py:273-283`). The grid
   recorded `hazard_one_node` for every separable cell (`sep.jsonl` counts), and `fit.py`,
   `packet.py` and `witness.py` remap by the fixture's `est`. With the scaffold as it stands, a
   separable fit is predicted with the one-node constants, which the plan says under-predict 3
   times (`:1340-1343`). The range is also a single R value (`R 4`, two static and two separable
   arms). A fit with one separable arm and one static arm (R 2), or with separable arms only, is
   outside it. The family's terms are all R-proportional (`RSJ`, `RT`, `RHJ`, `FRT`), so they
   scale such a fit down without evidence.
   Required: name the rule `fit_counts` uses (for example, hazard with one node and
   `len(separable) > 0`), with a count-wiring test that a separable fit gets `hazard_separable`.
   Either add separable cells at R 2 and 3 (one static plus one separable, and separable only), or
   state that R ≠ 4 is an extrapolation.

7. **should: the default-learner exclusion is acceptable under mode G, but it is stated only where
   a statistician reads, and the preview note contradicts it.**
   Evidence: mode G asks the guard to refuse only what could not fit (`plan.md:84-88`).
   Under-counting a learner's memory errs in the permitted direction, and C1 sets the precedent
   (`survival/_memory.py:26`). But `gap.jsonl` already shows MTP and SDR MTP at 0.87: the default
   library's traced peak exceeds the margined prediction even at T 2, R 2, 5k. At 100k a 300-tree
   forest with `min_samples_leaf=10` alone can hold hundreds of MiB. The T 8 cells did not finish
   in an hour, so the size of the gap at realistic scale is unknown. The plan states the exclusion
   in the docstrings and the technical reference (`:1479-1480`), and the calibration learners'
   own memory is inside the constants, so "excludes a learner's own working memory" is imprecise.
   The user-guide sentence (rev 8, `:1195-1196`) and the preview note ("The fit is predicted to
   need about X at its peak", `:1105-1107`) both read to a data scientist as the fit's whole need.
   The plan keeps a placeholder for 4 of the 8 gap cells (`:1430-1431`).
   Required: word the exclusion as "the arrays the estimator holds, calibrated with
   GLM/logistic/linear learners; other learners' own memory is not counted". Put it in the
   user-guide sentence ("a fit that passes the check can still run out of memory with heavier
   learners") and in the preview note. Make the remaining gap cells a packet record, not a plan
   placeholder. One isolated default-library nuisance fit at 20k and 100k (a single Super Learner
   on `n × p`, traced) would let the technical reference state the size of the gap where the
   whole-fit cells are too slow.

8. **should: two mutation controls fail by a small amount, and the term the first review was about
   has no control.**
   Evidence: in `witness-probe.jsonl`, the iterated-mean `R H J` control leaves 0.89 and the
   backward `R T J, T J` control leaves 0.86. They meet the 40 per cent share rule, but they start
   from 1.82 and 1.53, so an 11 to 14 per cent drift in allocation lets them pass silently. The
   share rule was the wrong proxy, and the post-mutation ratio is the quantity that matters. No
   control drops `R p` or `p`, although the missing `R p` interaction was the first review's
   finding 1. At the policy-path fixture the `path_peak` floor alone covers the fit (the first
   probe row shows a dropped share of 0.0). The control removes `T U`, `T U J` and the floor
   together, so the family's `T U` terms are never witnessed on their own.
   Required: choose fixtures whose post-mutation ratio is at most about 0.7. For the backward
   pass, a larger R or T at n 2,000 should do it. Add a width control (`R p`, `p` dropped on a
   wide LTMLE fixture, R 4, P 128 or less, at n 2,000). State that the policy control witnesses
   "family terms plus floor" and that `T U` alone binds only above the fixture's U.

9. **minor: numbers that the evidence does not carry.**
   "Axis extensions T 12 … 1.25 to 2.23" (`:1390`): the T 12 cells read 1.25 to 1.32. The 2.23 is
   the six-level LTMLE survival cell. "A six-level node 1.27 to 1.46": `fit.out` gives 1.40 to
   2.23. "J 3 1.27": 1.27 to 1.77. "Censoring 1.23 to 1.82": censoring reaches 1.72, and the 1.82
   is `repeats = 2`. The fitted-results row for `ltmle_continuous` gives min 1.25 for all n, while
   100k is 1.78. "Below 5k … the prediction over-counts": the 2k witnesses for `hazard_one_node`,
   `hazard_paths`, IPSI and MTP read 1.251 to 1.275, which is the LP floor, not over-counting. The
   `packet.out` heading "calibrated ranges (fitted cells)" includes checked `ext` cells; that is
   why it prints `hazard_paths R (1, 8)` against the plan's ≤ 4. Required: regenerate these lines
   from `fit.out`, and label the packet table "fitted and checked".

10. **minor: the scaffold differs from the plan.**
    `FACTOR = 3.0` (`_memory_guard.py:309`) against the plan's `k = 3.5`, and `WORKER_SHARE` is
    empty (`:144`), so every family takes `w = 1`. The plan says the `n_jobs=1` remedy appears
    "when workers add more than a draw" (rev 8 `:1090`), but `check_fit` adds it whenever
    `jobs > 1` (`:351`), including F 1, where no fold fans out. Required: these belong in the
    implementation diff. List them in the implementation checklist so the review can tick them.

11. **minor: the refusal's wording, as a user meets it.**
    The message lists "1 draw" (`:345`), which is the package's word, while the user passed
    `repeats=`. The size is printed rounded (`size(predicted)`), but the override takes bytes, so
    the user has to convert. When the counts lie outside the calibrated ranges, the refusal and an
    admitted preview say nothing, and that is exactly where the prediction can under-count or
    exceed `k`. Required: say "repeats" (or omit it at 1). Name the predicted bytes, or say "a
    value above X". When any count is outside the family's calibrated range, add one clause ("this
    fit lies outside the calibrated range of the memory model, so the prediction is an
    extrapolation"). The guard holds the range table, so this costs nothing.

12. **minor: say how concurrent refits are counted.**
    A refuter or study that runs several guarded refits in parallel processes checks each refit
    against `available_memory()` in its own worker, without counting its siblings. The plan's
    registered-cell rule (per-worker prediction against the machine's share, rev 8 `:1136-1145`)
    covers studies. Required: one sentence in the technical reference that the guard predicts one
    call, and that parallel callers own the sum.

## The first review's findings

| # | status |
| --- | --- |
| 1 `p` without `R` | resolved (`Rp`, `Tp`; wide cells at R 4, P 128, T 8 fitted). No mutation control on it (finding 8). |
| 2 path fits beyond T 8 | resolved (J2g; T 10 and 12 path cells fitted, 100k T 12 at 1.29). |
| 3 policy path fits | resolved (U 4 to 18 fitted; max with `path_peak`). |
| 4 defaults outside the grid | (b) F 10 and (c) default B resolved; my F 10 and default-B probes passed (1.51, 1.31). (a) partly: stated, but not where users read, and gap cells pending (finding 7). |
| 5 workers and bootstrap | formula, fold unit and joblib resolution resolved; `w` measured only at F 3 (finding 2); `k` at j > 1 (finding 4). |
| 6 replicates re-enter | resolved (`estimator.py:7771`); the planned witness is right. |
| 7 MARGIN | measured. Binding cells missing (finding 3). |
| 8 ranges | stated, with an extrapolation rule. Uneven criterion, box claim, censoring (finding 5). |
| 9 mutation fixtures | mostly resolved. Thin controls, width control (finding 8). |
| 10 two-cause fixture | resolved (`ltmle_two_cause` completes at 2,000, margined 1.96). |
| 11 counts | resolved for the counts the grid recorded. Separable family (finding 6), width cost (finding 1). |
| 12 numbers | partly (finding 9). |
| 13 binned-density guard | resolved in wording (`:1337`, `:1479`). |
| 14 wording | resolved (`held=False` gives "at its peak"). Further wording in finding 11. |

## Checked, not findings

- **Upper bound inside the ranges.** All 13 completed probes, at in-range or near-range shapes off
  the grid, gave a margined draw at or above the traced peak (1.237 to 1.688). Three sat below the
  unmargined draw (finding 5). No probe under-predicted after the margin.
- **The LP.** Scaling each column by its maximum makes the 100k cells weigh about 5 times the 20k
  cells, and the minimum-sum objective yields a vertex with many zero constants. A zero constant
  is a risk only where its term is uncorrelated with the kept terms over the grid. J enters LTMLE
  only through `RSJ` and `RHJ`, and T enters IPSI with no `T`, `Tp` or `RT` term. Yet my J 3 × T 8
  × R 4 and T 12 × R 4 × F 10 × J 3 probes held (1.25 to 1.39), so I found no term whose absence
  bites inside the ranges. The hazard families have 1 to 2 cells at 100k, one of them binding
  (`hazard_one_node` at 1.25). Linear scaling in n between 20k and 100k rests on those cells and
  on J2g's removal of the superlinear array. The plan's n range "5k-100k" is honest, but it should
  say "one or two 100k cells" for the hazard families. That is a wording point, not a separate
  finding.
- **Least-squares refits.** On a shape where both learners complete (LTMLE and SDR survival T 4,
  R 4, F 3, H 4, 20k), the GLM and least-squares outcome fits gave the same traced peak to 0.1 MiB.
  The peak sits in the package's own arrays, so refitting singular cells with least squares does
  not bias the constants. The plan should say this in one line (finding 5b).
- **The replicate skip and `repeats`.** `_replicate_estimator` sets `_check_memory = False`
  (`estimator.py:7771`), and `_refit_template` keeps the check with the stored budget.
  `repeats > 1` with `n_bootstrap` is refused at construction (`estimator.py:5195`), so a
  replicate never holds several draws and `bootstrap = draw` per replicate is the right unit.
- **Resolving `n_jobs`.** `effective_jobs` uses `joblib.effective_n_jobs`, which consults the
  active backend in the same way `Parallel(n_jobs=jobs)` in `map_parallel` (`utils/parallel.py:160`)
  does, including negative values and loky's cgroup-aware CPU count. Every fold map
  (`sequential.py:5588`, `sdr.py:534/733`, `ipsi.py:580`, `_nuisance.py:1304`, `learned.py:866`)
  goes through it.
- **The bootstrap term at j > 1.** Measured replicates hold 0.61 to 0.62 of a draw, and the formula
  counts `draw + panel`. Predicted over (parent traced + worker RSS) is 1.35 to 1.36 at F 3, B 4.
  The term is conservative. Its effect on `k` is finding 4.
- **Policy path counts.** `policy_paths` is set only when a slot draws from a policy
  (`estimator.py:6360-6362`). Deterministic path fits count `plans = R` and `paths = None`. That
  matches the grid. The plan's phrase "slots on a path fit" (`:1335`) should read "on a policy
  path fit".
- **MARGIN against RSS on the cells measured.** Margined draw / cold RSS is 1.08 to 1.35 at 20k and
  1.18 to 1.71 at 100k (`packet.out`). The default BLAS threads changed RSS by at most 0.02.
- **Witness bounds.** At n 2,000 the bound fixtures read 1.25 to 1.96 margined, inside
  `[1, 3.5]`. The two-cause fixture completes.
- **Declarations.** The calibration runs (`a3f1a6d0`, 07:25), RSS, default-library and worker runs
  (`e559c427`), least-squares refit (`c26f090a`), separable family (`e4e539d5`) and gap shrink
  (`3f3ddbc9`) were committed before their results (`d93b1db6`, 12:49). The separable family and
  the narrowing of the path R range were chosen after seeing data, and the plan says so.
- **Facade, scoping, error class, `density_bins=` remedy and the two guards' `None`.** As in rev 8,
  and unchanged by rev 9. The scaffold switches the guard off for `SurvivalCTMLE` and
  `SurvivalDRTMLE`.
