# X46 pre-queue design review: `longitudinal-repeated-crossfit`

Reviewed at cleverly-tmle `acaf82d1` (clean, equal to its upstream). Inputs: `X46-plan.md` rev 2.1
section 5, `X46-progress.md` stage 2 and the 2026-10-15 entries, the two study modules, the
fixture directory, the design test, the sizing probe and its `reading.csv`, the staged page and
registration patch. Law I's size (80,000) is the parent's decision and is not re-raised here.
Scratch: `_x46/designreview/` (scripts and logs named below).

## Verdict

**Fix then queue.** The laws, truths, cells, controls and the part/resume machinery are sound, and
no gate can pass for the wrong reason on the declared names. Four process and declaration gaps
must close before the first part runs. Each of them can turn a completed 104 CPU-h run into a
full rerun.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 4 |
| minor | 8 |
| nit | 4 |

## Commands run

| command | result |
| --- | --- |
| `python -m tests.unit.test_longitudinal_repeated_crossfit_design` | declaration table, `declaration.log` |
| `pytest tests/unit/test_longitudinal_repeated_crossfit_design.py` | 84 passed in 5.4 s (`design_test.log`) |
| `pytest tests/unit/test_longitudinal_repeated_crossfit_study.py` | 4 passed in 5.0 s (`driver_test.log`), including the chunked resume of `rate_2000` |
| `predictive.py` | joint predictive family by pilot bootstrap (`predictive.log`) |
| `pooled_rule.py` | the project-memory arm-pooled rule, applied literally (`pooled_rule.log`) |
| `point_c.py` | point family under the SE-ratio spread constant 1.0692 (`point_c.log`) |
| `ladder.py` | ladder control rule and pilot slope (`ladder.log`) |
| `part.py --part rate_2000 --first 2`, then `--first 3`, then with a foreign-host `_lock` | resume and lock behaviour (`resume_smoke.log`; scratch deleted afterwards) |

## Findings

### Major

**MA1. The resume path does not survive a reclaimed container as written.** Plan 5.7 says a
reclaimed container "loses at most one part". That holds only while the local disk, the commit
and the package versions survive. Three facts break it:

| fact | evidence |
| --- | --- |
| Checkpoints live only under `$LOCALAPPDATA` on the container disk | `part.py:46-52`, `regenerate.py:393-397`; `X46-progress.md` "Run commands" sets `/home/claude/x46-runs` |
| The scratch key holds HEAD and the numpy, scipy, pandas and scikit-learn versions | `regenerate.py:320-363` (`git_state`, `python_versions`, `run_key`) |
| The venv is not built from `uv.lock`: installed numpy 2.5.4, scipy 1.18.1, pandas 3.0.6, scikit-learn 1.9.1; `uv.lock` pins 2.4.6, 1.17.1, 3.0.5, 1.9.0 | `python_versions()` against `grep uv.lock`. AGENT-BRIEF's `uv pip install -e ".[dev,docs]"` resolves fresh, so a venv rebuilt on a new container can change the key |
| A lock left by a dead driver on another host refuses the resume | `resume_smoke.log`: `RuntimeError: refused: another driver holds .../_lock: pid 12345 on old-container`. `host_lock` removes a stale lock only on the same host (`regenerate.py:456-480`) |
| Any commit on the run branch (a merge of main, a docs fix) orphans every checkpoint | the key's `git.head` |

Remediation, before the first part:
1. Run from a dedicated pushed branch at the declaration commit (for example
   `agent/beta-x46-declared`), not the working thread branch, and take no commit on it until the
   artifact commit.
2. Save the environment: `uv pip freeze > x46-env.txt` in the plans repo. Rebuild a new container
   with `uv pip sync x46-env.txt` then `uv pip install --no-deps -e .`. Check
   `python_versions()` and `_key.json` before the next part.
3. After each part or `--first` chunk, archive `<scratch>/checkpoints` and `_key.json` (not
   `_lock`) and push the archive to a durable place, for example a plans-repo branch. The
   pickles are small (about 1-2 KB per replicate).
4. Write the restore procedure into the progress file: restore the archive, delete a foreign
   `_lock`, verify the key, resume.

**MA2. One recorded fitting failure makes the declared run impossible to finish without a full
rerun.** `_fit` raises on any recorded failure
(`longitudinal_repeated_crossfit_properties.py:399-404`). The failure is checkpointed like a
success (`replication.py:306-361`), so a resume replays it and raises again. The only way out is
a code change. A code change moves HEAD and orphans every checkpoint (MA1). `FAILURE_BOUND = 0.01`
is declared but unused (`:100`). The probe ran about 15,000 fits with no exception, but it has no
failure handling at all (`run.py`, warnings suppressed at `:105`, `:175`), so it bounds the rate
only loosely (95% upper bound about 2e-4 per fit, against about 47,000 declared fits).
Remediation: before the declaration, either implement the bound now (publish each cell's failure
count; compute the verdict on the successes when the share is at most 0.01; a larger share is
red), or declare in the module that a failure is a defect suspect and give the procedure that
re-reads the summary without refitting. The first is the robust choice.

**MA3. The declared red-cell reading in the module is incomplete.** AGENT-BRIEF "Reading a red
calibration row" requires the reading to be declared before the run. The module docstring
(`longitudinal_repeated_crossfit_properties.py:46-54`) omits four things that plan 5 and 5.6
declare or need:

| missing | where it is required |
| --- | --- |
| the owner `X46-finite-sample` | plan 5 header ("declared in the declaration commit"); no occurrence in the study code (`grep X46-finite-sample` empty) |
| what follows when a red calibration row's SE-ratio interval excludes 1 and the diagnosis finds no defect | AGENT-BRIEF: "report it only when the diagnosis finds no defect"; plan 5.6: "or shown to be finite-sample by the diagnosis". This is the most probable red mode (MA4): a true ratio near 1.05 gives an interval near [1.03, 1.07] |
| the reading of a red `ipsi_primary`, `repeat_stability` or ladder row, and of a recorded failure (MA2) | plan 5.6 covers calibration, band and increment rows only |
| the band cells' declared pass probabilities stated beside a verdict | plan 5.6 |

Remediation: declare the four items in the module docstring (or a `RED_CELL_POLICY` tuple, as
`canonical_full_refit_bootstrap.py:101-117` does). For the excluded-1 case, declare the diagnosis
in advance: the label's `single_draw_reading` row against the median row, the
`split_displacement` share, and the pilot reading in `reading.csv`. A red median row whose draw-0
row is equally off, with a share below 0.01, is a single-draw finite-sample reading after the
diagnosis finds no defect. It goes to reporting with the owner. A red median row whose draw-0 row
is green is a repeat-layer defect suspect.

**MA4. Item 4: the predictive rule is the right risk measure but cannot size this study; keep
6,000 and declare the risk correctly.** The design test multiplies nine per-cell predictive
probabilities as if independent (`test_longitudinal_repeated_crossfit_design.py:590`), giving
0.5115. The pilot errors are not independent. A joint bootstrap of the pilot samples
(`predictive.py`) gives SE-ratio correlations of 1.000 for D-LTMLE with D-SDR and 0.595 for I x2
with I x0.5. The joint predictive family is 0.5497 at 6,000.

| calibration replications | joint predictive family (c = 1) | same, c = 1.0692 | independent product |
| --- | --- | --- | --- |
| 6,000 | 0.550 | 0.481 | 0.500 |
| 8,000 | 0.673 | 0.620 | 0.631 |
| 12,000 | 0.790 | 0.758 | 0.760 |
| 16,000 | 0.843 | 0.821 | 0.820 |
| 24,000 | 0.890 | 0.878 | 0.874 |

The project-memory rule, applied literally (`pooled_rule.py`): the seven distinct cells give
Q = 7.71 on 6 df (p = 0.26), pooled mean 1.0037, and tau at its 80% upper bound 0.0275. The
family is 0.352 at 6,000 and 0.601 at 16,000. With true ratios spread as N(1.004, 0.030^2), even
infinite replications leave about 2% per cell outside [0.93, 1.07]. The family limit is then
about 0.86, so no multiple of 400 reaches 0.95.

Judgement:
- The pooled form is the wrong model here. X39's review restricts pooling to arms of one estimator
  and one n regime (`X39-plan-review.md:233-240`). These seven cells span five laws, three
  estimators and two sizes. Seven arms cannot bound tau tightly, so the 80% bound alone makes the
  rule infeasible.
- The per-cell form (tau = 0, each cell's own pilot, joint errors) is the right predictive model.
  It is still not a usable sizing rule. Its shortfall is pilot uncertainty about true ratios
  within about 0.05 of 1 (pilot SD 0.011-0.021). Replications cannot remove that, and even
  24,000 (4 times law I's 66.5 CPU-h) reaches only 0.89. The only lever that satisfies it is a
  larger pilot. For law I that would take roughly 9 times the 1,200-sample pilot, more CPU than
  the study.
- The binding rules hold at 6,000: AGENT-BRIEF's perfect-calibration rule gives 1.0000 per cell
  (`point_c.log`), and the point family is 0.9825. With the more conservative spread constant
  1.0692, fitted to AGENT-BRIEF's 0.95 at R = 2,400, it is 0.9538.

Remediation (no weakening): keep 6,000. Compute the predictive family jointly: count each D pair
once and draw the I pair jointly, or adopt `predictive.py`'s bootstrap. Declare 0.55 as the
probability that the family is green, with MA3's diagnosis path for the likely red. Optional and
cheap: extend the D, S, C and M pilots by about 4,000 samples each (about 5 CPU-h). That sharpens
the five cheap cells but leaves law I's pair as the limit (about 0.80 jointly).

### Minor

**mi1. The calibration, primary and band cells are blind to the split adjustment.** The pilot's
median displacement share (`reading.csv`, column `share`) is 0.0038 and 0.0025 (D), 1.2e-4 and
1.3e-4 (I at 80,000), 8.5e-4 (S h2), 0.0050 (C) and 0.0037 (M). The (3.14) displacement term
moves a reported SE by at most about half of that, 0.25% or less. So these cells would pass
with draw-0's variance, or with (3.14) without its displacement term. Under the M1 mutation
(reuse one draw) they would pass too, because the median then equals a valid single draw. Only
two gates see the repeat layer. `repeat_stability` reads spread ratios of 0.62-0.73 against
exactly 1 under M1. `repeat_increment` at S horizon 3 has share 0.0077 and an increment of
+0.0165. This is by design (plan 5.3: "a gate on it would have no power; 4.2 and 4.3 carry the
exact check"), and the controls do show what they target. The staged page, however, does not
say it. Remediation: add a Limitations row stating the measured shares and that the split
adjustment rests on the unit witnesses 4.2 and 4.3. Do not describe the calibration cells as
evidence for the displacement term.

**mi2. The stability witness for nonzero split spread is vacuous.** The design test asserts
`row.share > 0` (`test_longitudinal_repeated_crossfit_design.py:548`). Natural course at 80,000
has share 1.7e-15, which is floating-point noise, and it passes that assertion. Its spread ratio
also reads 0.714 (SE 0.079, `reading.csv` row `stability_i@80000`), so the gate statistic itself
"passes" on rounding noise. The declared names have real spread (x2 share 6.1e-5, ten orders
above rounding), so no declared gate is affected. Remediation: use a floor such as `share > 1e-8`,
and add a run-time check in `stability_verdicts` that the one-draw spread exceeds a rounding
floor.

**mi3. The ladder's 2,000 control cannot fail, and the slope is not computed in the design
test.** The shared control rule passes when the 99% exact upper bound is below 0.95 or the lower
bound is at least 0.90 (`property_verdicts.py:316-319`). At 800 replications the two regions
cover every count (`ladder.log`: "control fails for k in none"). Plan 5.3 lists this rung as the
control for "a median that converges slower than root n". The slope exclusion of -0.25 is the
real check. Plan 5.4 says the design test computes the slope pass from the smoke; it does not.
The pilot gives SD x sqrt(n) of 2.917 at 2,000 against 2.587 at 8,000, a segment slope of
-0.587. A three-rung slope near -0.55 passes, with an estimated interval half-width of about
0.05. Remediation: compute the slope pass probability in the design test from `d@2000` and
`d@8000`. Do not present the rung as a slow-convergence control, and leave it out of a
"cells pass" tally or mark it as unfailable.

**mi4. The documented run commands are refused.** `X46-progress.md` "Run commands" and the README
export four thread variables. The run refuses `VECLIB_MAXIMUM_THREADS is unset, not 1 (rule R6)`
(`resume_smoke.log`, first attempt). Remediation: add `VECLIB_MAXIMUM_THREADS=1` to both.

**mi5. The plan's section 5 is stale against the code.** Plan 5.1, 5.2, 5.4 and 5.8 still state
law I at n = 40,000 and a budget of 61-70 CPU-h (`X46-plan.md:484, 519, 523, 655-660, 778, 793`).
The code and progress file state 80,000 and about 104 CPU-h. Remediation: record rev 2.2 (or a
dated addendum) before the declaration, so the declaration commit, the plan and the page agree.

**mi6. The wall time has a wide band.** The budget arithmetic checks out at the probe medians:
6,000 x 39.9 s = 66.5 CPU-h for `calibration_i`, 1,600 x 39.9 s = 17.7 CPU-h for `ipsi_primary`,
and 400 x (39.9 + 13.3) s = 5.9 CPU-h for `stability_i`, about 104 CPU-h in total. The 80,000
pilot ran 1,015 s per 100 fits at 4 workers, which agrees with 3.3 h per chunk of 1,200. The
70,000 pilot ran 900-1,600 s per 100 fits. Remediation: plan for 3.3-5.3 h per `calibration_i`
chunk and 26-40 h of wall time. Peak memory is 825 MB per worker, 3.3 GB at 4 workers, inside 16 GB.

**mi7. Two reclaims can stop the run.** If a reclaim kills a replicate in flight, `_count_kills`
counts it against that replicate, and the replicate is re-run alone. A second kill while it runs
alone raises `KilledReplicate` (`replication.py:383-407`), even when the cause was the container
both times. Remediation: in the restore procedure (MA1), delete the `.kills` and `.started`
markers of the in-flight replicates before resuming.

**mi8. The staged grid row misstates the primary.** It reads "1,600 replications x n=8,000 on five
laws". The `StudyRecord` primary holds four laws (D, S, C, M); law I's primary rows are the
`ipsi_primary` family at 80,000 (`longitudinal_repeated_crossfit.py:184-190, 222-228`). The
"worst standardized bias" must include `ipsi_primary`, where the pilot reads +0.067 and -0.077
SD. Remediation: fix the text in the artifact commit.

### Nits

- n1. Plan 5.2 says the pointwise control "must fall below 0.92". The shared rule, which the code
  and design test use, is an upper bound below 0.95 (`property_verdicts.py:802-803`). Align the
  plan text.
- n2. D-SDR equals D-LTMLE under cell means: the pilot's SE-ratio bootstrap correlation is 1.000,
  and the bias and ratio agree to 1e-4. The SDR cells exercise SDR's code path, but they add no
  independent statistical evidence. The page could say so.
- n3. The shrunken-SE factor 0.70 shows only that the gate sees a 30% error. A second derived arm
  at 0.90 would show the gate's resolution near its band, at no fitting cost. This is optional.
- n4. Every calibration and primary fit uses `random_state = 0`, so all 6,000 replicates share one
  set of three partitions. That is valid, because the folds are independent of the data. The
  configuration records it (`longitudinal_repeated_crossfit.py:314`), and the page could state it.

## Checks with no finding

| check | evidence |
| --- | --- |
| 1. Laws and exact truths | D: `dlaw.functional` against the `dlaw.TRUTH` closed forms, ratio included. I, S and C: oracle finite sums. C's marginal is the mixture of two exact halves (`discrete_law_longitudinal_incremental.py:530-565`); the cluster effect shifts L2 and Y only, and treatment depends on the observed history, so the g-formula of the mixture is the target. M: `M_STAR = 1.2304208` sets the exact curve correlation to 0 (from below -0.9); slope 0.180122, intercept b0 + m* b1 = 0.484322. All are pinned in the design test (84 passed). `g_bounds` does not bind (smallest cumulative products 0.0352, 0.0401, 0.0487) |
| 2. Controls show their failure | shrunken SE: power 1.0 per label (`test_the_shrunken_se_controls_have_power`). Pointwise band: pilot joint coverage 0.80-0.90 against the 0.95 bound, power 1.000 for all six labels. One-draw stability: the guard asserts the control reproduces draw 0 bit for bit (`properties.py:352-358`). M1 makes the paired ratio exactly 1, so the upper end is 1, not below 1, and the cell is red. Increment control: +0.0165 + 0.05 x 1.021 = 0.068 against a 0.03 ceiling, power 1.000. The fold draws move the estimate where these gates read (shares in mi1; stability ratios 0.62-0.73) |
| 3. Sizes | primary bias pass at least 0.9993 on every row, law I included; ladder positive rungs pass bias; band gates at least 0.99 predictively. Per-fit cells: law C has 160 clusters per training fold (above 40); law D at 2,000 has expected smallest training cells of about 14 rows or more |
| 6. `PhaseResult` and chunking | `draw_and_fit` returns `replication.result(...)` (`longitudinal_repeated_crossfit.py:568-580`; driver test asserts it). `--first` keys keep the full requested count, so chunks share the declared run's label and checkpoints (`properties.py:394, 408-432`). Smoke: `rate_2000 --first 2` then `--first 3` reused 2 replicates; checkpoint writes are atomic (`replication.py:356-361`) |
| 7. CPU arithmetic | as in mi6, at the probe medians |
