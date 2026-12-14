# X138 plan A1, review 2 (independent plan reviewer, 2026-12-09)

Reviewed: `plan-a1.md` (revision 2), `plan-a1-review-1.md`, `probes/p08-results.md`,
`p02_calibrate.py`, `p03-results.txt`, `p04_witnesses.py`, `p04-results.jsonl`,
`p08_fit_ledger.py`, `p08_micro.py`, `brief-calibrate.md`, `plan.md` (deviations included), and
cleverly-tmle `claude/x138-cost` 471a051d (`learners/_cost.py`, `_cost_check.py`,
`_planned_fits.py`, `learners/super_learner.py`, `learners/_fitting.py`,
`learners/library.py`, and the engines' `builder.build` calls).

I ran three micro checks (`/tmp/rv2/q_curve.py`, `/tmp/rv2/threads.py`, `/tmp/rv2/prev.py`).
They use sklearn 1.9.1 and call `fit_learner(..., sample_weight=np.ones(n))`, which is the
Super Learner's call path. Each took under 5 minutes. One caveat applies to all three: the
p08 survival ledger (`p08_fit_ledger.py survival 3000 0`) kept one of the 4 cores busy the
whole time. Single-thread CPU numbers should be close. Treat the threaded numbers as
indicative, not calibration.

**Verdict: revise.** The direction is right. Recalibrating through the real call path, with
small rows, design composition, holdouts, fresh witnesses and a mutation control, is better
than the pilot, and I endorse it. But two problems are serious:
- The plan leaves out the configuration most users run: `threads_per_fit=None` with OpenMP
  unset, where boosting runs on every core.
- The model form for `q` is misspecified, by close to the whole 1.5x tolerance, as measured.

The mutation control is too weak to fail reliably, and the main new term (`q`) has no control
at all. These are design changes, not wording fixes, so the plan should come back once more.
All the fixes below fit the plan's frame and cost little runtime.

## Findings

### 1. Blocker: the thread factor leaves out the default configuration, and threads inflate weighted boosting far more than 1.3x

The plan's evidence:
- Item 6 adds a boosting thread factor "for `threads_per_fit > 1`" only.
- Every witness so far ran with `OMP_NUM_THREADS=1` set at the top of the probe
  (`p04_witnesses.py:21-22`, `p08_fit_ledger.py:17-18`).
- The plan does not state the acceptance witnesses' runtime settings.

The code treats the default differently. At the default `threads_per_fit=None`, gradient
boosting uses every OpenMP thread. `_cost_check.best_wall_hours` spreads it over
`min(cores, _openmp_threads(cores) x jobs)` (`_cost_check.py:206`), so it assumes a speedup.

My measurements show the opposite. One `HistGradientBoostingClassifier` fit through
`fit_learner` with all-ones weights, half binary and half continuous, width 44:

| rows | threads | weights | CPU s | wall s |
| --- | --- | --- | --- | --- |
| 1752 | 1 | ones | 1.35, 1.52 | 1.36, 1.52 |
| 1752 | 2 | ones | 3.33, 3.26 | 2.76, 2.64 |
| 5000 | 1 | ones | 1.45, 1.51 | 1.48, 1.52 |
| 5000 | 2 | ones | 3.79, 3.71 | 3.06, 2.92 |
| 1752 | 3 | ones | 5.33, 5.11 | 4.22, 3.94 |
| 20000 | 3 | ones | 7.89, 7.58 | 5.57, 5.36 |
| 1752 | 2 | none | 0.79, 0.65 | 0.42, 0.35 |
| 5000 | 2 | none | 0.93, 0.84 | 0.50, 0.44 |

On the weighted path, more OpenMP threads multiply CPU by 2.4x at 2 threads and by 2x to 5x
at 3 threads. They also make the wall time longer, not shorter. That fits the p04 LTMLE
witness, whose CPU is 1.8x its wall time at `threads_per_fit=4`. The likely cause is
threaded (or spinning) work around sklearn's weighted binning.

What this means for users:
- **Under-pricing.** A user on an 8- or 16-core laptop at the defaults would have boosting
  CPU under-priced by a large, core-dependent factor.
- **The firing rule errs in the wrong direction.** The best-case wall assumes boosting gets
  faster with more cores, when it gets slower. So the warning can stay silent on fits that
  take over an hour.
- **Neither check can show it.** p09 (threads_per_fit 1 vs 4) and the thread arm (5k and
  30k, mixed family) do not cover this configuration, and no witness can show it either.

Fix:
- **Measure every thread setting.** Make the thread arm a function of
  `(member, rows, threads)`. Use rows {1k, 2k, 5k, 30k}, threads {1, 2, 4}, all three
  members (`threads_per_fit=k` also sets the forest's and the lasso CV's `n_jobs`), and two
  repeats. Measure both CPU and wall. Run the arm alone on the machine, never beside the
  other calibration process.
- **Apply the factor at the default too.** At `threads_per_fit=None` it applies to boosting
  at `_openmp_threads(cores)` threads.
- **Take the speedup from measurement.** Replace the boosting spread in `best_wall_hours`
  with the arm's measured wall speedup, which can be below 1. Do not assume it is the
  number of threads.
- **Cover the default in acceptance.** At least one witness runs at `threads_per_fit=None`
  with `OMP_NUM_THREADS` unset on the 4-core runner, and every witness's runtime and
  environment are written in the brief.
- **Bound beyond the measured threads.** The arm cannot reach 8 or 16 threads, so the
  warning must say the boosting price is measured up to 4 threads. Above that it should be
  priced at the 4-thread factor and flagged as extrapolated, using the same mechanism as
  rows beyond 90k.
- **Record the cheaper fix for part B.** Passing `None` for uniform weights removes most of
  this. Record that as part B's motivation, as item 7 already does.

### 2. Major: `d q + e q log n` on the log scale is the wrong shape in `q`, and it costs up to 1.45x at interior shares

The physics is additive: split search costs roughly `n_cont x f(n) + n_bin x g(n)`. So
`log s` is concave in `q`, not linear. Measured at 5000 x 44 with all-ones weights, one thread
(seconds, mean of 2):

| member / task | q = 0 | 0.25 | 0.5 | 0.75 | 1 |
| --- | --- | --- | --- | --- | --- |
| forest / regression | 4.23 | 9.5 | 13.4 | 18.1 | 24.1 |
| forest / classification | 1.32 | 2.29 | 3.74 | 4.58 | 6.44 |
| boosting / classification | 0.48 | 1.2 | 1.5 | 2.05 | 3.4 (noisy) |

How the two shapes fit:
- **Log-linear interpolation fails.** For forest regression it predicts 6.5 s at `q = 0.25`
  (1.45x low) and 10.1 s at `q = 0.5` (1.33x low).
- **Raw-scale linear interpolation fits.** `4.23 + 19.9 q` gives 9.2, 14.2 and 19.1, all
  within 6%.
- **Review 1's own numbers say the same.** Its table (0.95, 1.98, 3.34, 5.10) is 1.5x low
  at `q = 0.5` under log-linear interpolation.

The grid makes this worse. Its `q` values are 0, 1 and the mixed family's roughly 0.2 to 0.4.
That 0.2 to 0.4 range comes from my count of the harness generator: about 5 of 12 columns
continuous at p 8, and 21 of 106 and 70 of 355 at p 30 and p 100. So the interior of `q` is
thinly identified. The witnesses' history designs (continuous time-varying covariates with
binary treatments and censoring) will sit in that interior.

A second argument comes from screened learners. Deviation 4 prices them "at the full design
width, which overstates, never understates". That holds for `q` only under an additive form.
Under a log-linear form, a screen that keeps mostly continuous columns can cost more per
column than the full design's `q` implies.

Fix:
- **Declare the effective-width form as a candidate.** Use
  `log s = log c + a log n + b log(w_bin + ρ w_cont) [+ ab log n log(...)]` with
  `ρ = exp(ρ0 + ρ1 log n)`. Fit it by nonlinear least squares, and choose between it and the
  log-linear `q` form by leave-one-out error, as the plan does now.
- **Add interior shares to the grid.** Use `q ∈ {0, 0.25, 0.5, 0.75, 1}` at widths 106 and
  355 and rows {2k, 10k}. That adds about 24 cells per task.
- **Hold out an interior share.** Put a holdout at `q = 0.5`, for example 60k x 213.

### 3. Major: the `q` rule (more than 32 distinct values) prices low-cardinality columns as binary, and the witnesses' covariates are exactly those

Measured, one thread, all-ones weights, 5000 x 44:
- **Forest regression.** With every column an 8-level integer code (`q = 0` by the plan's
  rule) a fit takes 9.4 s. All binary takes 4.2 s and all continuous takes 24.1 s. So the
  codes column costs 2.2x a binary one and is priced as binary.
- **Forest classification.** Codes take 1.67 s against 1.32 s binary.
- **Boosting.** Codes cost the same as binary (0.54 s against 0.48 s).

Where this matters:
- The LTMLE and survival routes run with `categorical="codes"` (`p04_witnesses.py:48,51`).
- Real users have ordinal and count covariates.
- The pooled survival design has an interval index with up to 20 values.

The grid has no low-cardinality family, so neither the fit nor any holdout can see this.

Fix:
- **Count three classes of column.** Use binary (2 values), low-cardinality (3 to 32) and
  continuous (more than 32), each with its own `ρ` in the effective-width form (finding 2).
  Or count low-cardinality columns as continuous, which overstates boosting slightly.
- **Add a codes family.** Use integer codes with 3 to 10 levels at rows {2k, 10k} and all
  three widths.

### 4. Major: the mutation control is marginal for weights and absent for `q`

The weight mutation prices the witnesses with the old unweighted boosting prices. Its effect
on a whole fit depends on boosting's share:
- **LTMLE.** Boosting was 48% of member CPU in p08 (1250 of 2595 s). A 4x-low boosting price
  moves the whole-fit ratio to 0.52 + 0.48/4 = 0.64, or 1.56x low, if the new model is
  exact. If the new model is 1.1x high, the mutant sits at 1.42x and passes. So the control
  fails or passes on the luck of the main model's error.
- **ATE 5k x 60, all continuous, continuous outcome.** The regression forest dominates there
  (24 s forest against about 2.7 s boosting at 5k x 44, all continuous), so this witness
  cannot see the mutation at all.

The plan also has no control for its main new term. Review 1 (finding 10) proposed setting the
composition coefficient to 0. The plan drops that.

Errors can also cancel. A whole-fit 1.5x check can pass with boosting low and forest high.

Fix:
- **Log member fits on every acceptance witness.** Patch `fit` as `p08_fit_ledger.py` does,
  which is nearly free. With `n_jobs > 1`, patch inside the workers or run the ledger copy
  serially at the same `threads_per_fit`.
- **Judge each member group with a share above 10%.** Each must be within 1.5x of its
  modelled seconds at its logged rows, width and design shape.
- **Run two mutations, both re-pricings with no refit.**
  - (a) Price boosting from p02b's plain arm, with the same form. It must miss the boosting
    group by more than 1.5x on every witness where boosting holds more than 10% of the CPU.
  - (b) Set the composition terms to 0 (`d = e = 0`, or `ρ` set to 1) and refit `c`. It must
    miss the forest group by more than 1.5x on the all-continuous ATE witness and on the 60k
    all-continuous holdout.
- **State predicted shares beforehand.** Write each witness's predicted member shares in the
  brief beforehand, so it is known before running which witness each mutation must fail on.

### 5. Major: the families and holdouts are all synthetic; no real role design is timed

Review 1 (finding 9) listed "a longitudinal history design, rare-event person-interval rows"
among the families. The plan keeps only mixed, all-binary and all-continuous columns, and
prevalence 0.05.

The thing A1 must get right is that the plan-time counts of `q` and width, applied to an
engine's real design and real target, give the right per-fit price:
- constructed indicators;
- codes;
- iterated fractional regression targets (the 869-row regressions in p08);
- hazards on person-interval rows.

No check isolates that transfer. The whole-fit witnesses mix it with counting and threading.

Fix: add an "engine designs" holdout set to p03b.
- **Dump real designs.** Dump the actual design matrices and targets of three roles each from
  the IPSI acceptance witness's data generator (the earliest and last node's treatment and
  outcome designs) and from the rare-event survival witness (a hazard design and a
  censoring design). Each is one planned fit's data, so no learner runs.
- **Time them.** Time every member on them through `fit_learner` with ones weights, 3
  repeats, at their own rows.
- **Compare.** Compare against the model at the counts the engine plumbing reports.
- **Judge them like the holdouts.** Each must fall within 1.5x. They are read only after
  the form is chosen.

This tests item 4's plumbing and the target cause directly, at a few minutes of runtime.

### 6. Major: "design shape unknown" needs a defined point and firing rule; and it should almost never occur

Item 4 prices a role without a count "at `q` of 0 and 1 both, and its CPU range spans both".
For a forest that span is 5x to 6x (finding 2, table), so the range becomes about 50x wide.

The plan does not say:
- what the point estimate is in that case;
- which point the firing rule (best-case wall over 1 h) uses.

Every engine already holds its data at plan time and can count the distinct values per column.
So "unknown" should only arise where columns are chosen after a fit (screens). Under the
additive form, a screen is bounded above by the full design (finding 2).

Fix:
- **Require counts wherever a width is given.** Add a unit test parallel to "every engine
  reports widths".
- **Price screens at the full design's counts,** as deviation 4 does for width.
- **Rule for a remaining unknown role.**
  - The point sits at the design's worst shape (`q = 1`, or all columns continuous). The
    warning fires on that point, and the text says "design shape unknown: X to Y".
  - A spurious warning costs a user a sentence. A missed one defeats plan section 4's
    purpose.
  - The low end is the `q = 0` price divided by `SPREAD`.
- **Keep the unknown-shape range out of every check.** Never use it to judge a witness or
  holdout. Each witness must have every priced role counted, asserted in the probe, so the
  1.5x check is always against a single point at the counted shape. Judging against the
  0-to-1 span would be widening to pass.

### 7. Major: the plumbing in item 4 does not match the code

Item 4 says `PlanBuilder.build` takes `continuous: dict[str, tuple[int, int]]` by role,
"beside `widths`", and that "each engine already builds `widths`". No engine passes `widths`.
Every engine passes one fit-level `width=` range, for example:
- `estimators/tmle.py:2708`;
- `longitudinal/estimator.py:8485` (`history_widths`);
- `estimators/atmle_result.py:1068`, which is computed by hand.

`plan.md` deviation 2 records this. Two engines pass no width at all, so they are unpriced:
`survival/engine.py:1381` and `survival/longitudinal.py:1877`.

The plan also does not say how `q` pairs with the two ends of the width range. The narrow
design (the mechanism covariates) has a high `q`. The wide design (history plus binary
treatment and censoring columns) has a lower one. The point is priced at the mean width
(`_planned_fits.py:813`).

Fix:
- **Match the existing argument.** Give `build` `continuous=(at narrowest, at widest)`
  beside `width=`, or a per-class count tuple under finding 3. Name a helper for each width
  helper: `point_widths` → `point_shape` and `history_widths` → `history_shape` (via a
  `LongitudinalData.history_continuous(t)`).
- **Pair counts with widths.** Price each end at its own counts and the point at the mean
  counts over the mean width.
- **Cover every engine in the tests.** List every engine that passes `width=` in the unit
  tests, not only "point, longitudinal, survival, mediation".
- **Re-time the plan step.** Re-time it with p06's harness after the change. Counting
  distinct values at 100k x 100 should use a capped count (stop at 33), and `BlipProjection`
  is already at 4.5 s.

### 8. Major: the outcome of a failed regression check, acceptance witness or mutation control is not declared

Review 1's finding 11 asked what ships if A1's own checks fail. The plan answers only for
holdouts ("ships unpriced"). It does not say what happens when:
- the regression check (p04's three witnesses) fails;
- a fresh witness fails;
- the mutation control does not fail.

For the mutation control it says "the witnesses are redesigned", which leaves room for an
open-ended loop of redesign until something passes.

Fix:
- **Declare the outcomes now.**
  - A witness whose member groups (finding 4) show one (member, task) outside 1.5x ships
    that (member, task) unpriced.
  - A whole-fit miss with every group inside 1.5x points to counting or overhead, and
    blocks the merge for diagnosis.
  - A mutation that cannot fail means the check is void. The PR then states that this
    cause is untested. It does not trigger a redesign followed by a second look at the
    same data.
- **Treat the survival attribution as a gate.** The survival ledger is still pending (p08
  is running now, serial, so it cannot see `n_jobs=4` worker overhead). If whole-fit CPU
  minus member CPU is above 10%, or the survival regression check misses with its member
  groups inside 1.5x, then non-fit overhead is in play. That is outside A1's model and must
  be stated rather than absorbed.

### 9. Minor: the brief cannot yet be written mechanically

Missing:
- **The generators.** For the all-binary and all-continuous families: the distributions,
  the Bernoulli probabilities (balance changes how fast binary columns go constant), the
  correlation, and which columns carry the signal.
- **The prevalence mechanism.** For example, an intercept found by root-finding, as in
  `/tmp/rv2/prev.py`.
- **The new witnesses' data.** The harness specifications for the all-continuous ATE family
  and for the 5%-per-interval survival family. The harness may not generate either.
- **The witnesses' settings.** `threads_per_fit`, `n_jobs` and the environment (finding 1).
- **p03b's selection rule.** The meaning of "leave-one-out gain above 10%" (relative
  reduction in log RMSE?), and the order in which the form and prevalence choices are made.
- **The CPU meter.** Use psutil over the process and its descendants, as p04 does, rather
  than `os.times`. This matters if any member parallelism uses processes.
- **p09's machine.** It is planned "in this thread", but must not share the machine with the
  survival ledger now running.

Budget, from the current COSTS times rough family factors: the grid plus holdouts is about
1 h for classification and 2.2 h for regression. The plain arm roughly doubles that, and the
thread arm and the added cells (findings 2 and 3) add a few hours. So 10 to 14 h is a
reasonable cap. The plain arm's forests are redundant (forest cost with and without ones
weights is about equal, per p08 micro) and could be dropped if time binds.

### 10. Minor: replication and grid edges

- **Repeats.** Boosting repeats differ by up to 40% in my runs (2.83 against 4.07 s at
  `q = 1`), and holdouts are single fits. Declare 3 repeats at every non-90k holdout and the
  median as the statistic, fixed before the run.
- **Small rows.** p08's iterated regressions run at 869 rows, and survival at-risk sets can
  be smaller. Add 500 rows to the grid, or mark fits below 1k rows as extrapolated, as is
  done above 90k.
- **Prevalence.** Its effect is second-order (forest 3.63, 3.24 and 2.67 s at prevalence
  0.5, 0.05 and 0.01; lasso 0.94 to 1.30 s). The plan's treatment, including it only on a
  leave-one-out gain, is sound. If it enters, say how prevalence is known at plan time:
  observed binary targets give it, iterated targets do not.

### 11. Minor: the wall check measures little

On 4 cores the stated wall range is `[low spread over cores, point x 3]`, at least 36x wide.
"Wall inside the stated range" can then fail only through the threading pathology in
finding 1.

Report it, but put the weight on the CPU and member-group checks. After finding 1, use the
default-threads witness to check that the measured wall is above the stated low end
specifically.

## Review 1, finding by finding

| R1 | addressed? |
| --- | --- |
| 1 weights everywhere | yes (item 1) |
| 2 pilot design wrong | pilot dropped; composition modelled, but on synthetic families only (findings 3, 5) |
| 3 targets | partly: prevalence only; fractional iterated targets and real hazards untested (finding 5) |
| 4 screen margin | moot (no pilot) |
| 5 ratio not flat in rows | yes (1k, 2k rows); below 1k still extrapolated (finding 10) |
| 6, 7 cutoff, pilot bound | moot |
| 8 attribution (threads, survival) | partly: p09 omits `threads_per_fit=None`; survival ledger still pending and not gated (findings 1, 8) |
| 9 deterministic recalibration | yes, but its suggested history and person-interval families are dropped (finding 5) |
| 10 independence and mutation | partly: regression check yes, new families yes; the composition mutation is dropped and the weight mutation is marginal (finding 4) |
| 11 failure rule | only for holdouts (finding 8) |
| 12 warnings no-change | yes (unit test kept) |
| 13 wording | moot; the docs must now describe "design shape" and the thread caveat |

## Summary

Keep the design. Before running p02b, revise it in these ways:
- price threads in the default configuration, and witness that configuration (blocker);
- choose an effective-width (additive) composition form, with interior shares and a
  low-cardinality class;
- add per-member ledgers to the witnesses, with a weight mutation and a composition
  mutation that can each fail;
- time real engine designs as holdouts;
- define how an unknown design shape is priced and fired on, and make it rare;
- match the plumbing to the fit-level `width=` API;
- declare every failure outcome now.
