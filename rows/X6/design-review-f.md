# X6 part (f): design review of the `concrete` comparator phase

Reviewer: independent study design review, 2026-11-19. Code at `x6-part-f` head `bde14558`
(also `origin/claude/x6-part-f`), diffed against main `961d28f8`: six new files, no library
code. Spec: plan rev 5, sections 2.6, 3.6, 4.6, 5.6, and `sources.md` section 6. Runner brief:
`runner-brief-f.md`. Rules: `CLAUDE.md`, `docs/development/method-benchmarking.md`,
`docs/development/testing-strategy.md`. Nothing declared has run. I wrote nothing in the code
worktree. My probes are in `rows/X6/exploratory/review-f/` (scripts and outputs). They import the
worktree's modules read-only.

**Verdict: redesign P1's reading before the run. The rest declares after fixes.** One blocker
(B1). As declared, the P1 reading ("every estimate within 2e-3 of concrete's on every draw")
fails with near certainty, for two independent reasons that have nothing to do with whether
cleverly's walk is right. The numerical forms the docstring names as covered by the tolerance
are larger than the tolerance on their own. The factual-tilt walk on the P1 fit also depends on
its path at the 1e-2 scale, and concrete's step schedule and tilt are not cleverly's. A failed P1
would then read as a parity failure and cost a 25 to 30 CPU-hour rerun. The fix is cheap: a tight
gated check of the initial plug-ins in a shared form, plus a targeted-estimate reading that is
reported, or set from a small pilot. P3 is well powered and is not trivially guaranteed. Seeds,
publish, the R conventions, the patch hygiene and the fast tier all check out, apart from four
should-fix items (S1 to S4).

## What I ran

- **concrete's source, first-hand.** I fetched the CRAN archive tarball through the proxy into
  its own empty directory and read it as data, without installing or executing anything. Its
  SHA-256 is `4b7a6735…1c1416`, equal to `TARBALL_SHA256` (`continuous_survival_concrete.py:124`)
  and the Dockerfile `ARG` (`tests/canonical/concrete/Dockerfile:10`).
- **Fast tier.** `test_continuous_survival_concrete.py`, `test_canonical_runner_parity.py` and
  `test_canonical_line_endings.py` gave 1,409 passed and 7 skipped (the six replay tests, plus the
  runner-sources hash check for an unrun study). `test_docker_hygiene.py`,
  `test_harness_fixture.py`, `test_canonical_resume.py`, `test_study_provenance.py` and
  `test_harness_failures.py` gave 759 passed.
- **The initial-form gap** (`forms.py`, `forms.out`; validated by `check_init.py`). This takes the
  P1 hazards exactly as `ConcreteCoxHazard("interaction")` builds them, on 100 draws of the base
  law at n = 1,000. Each arm's risks are computed in cleverly's form (product limit, $S(u^-)$)
  and in concrete's form ($e^{-\Lambda}$, $S(u)$ after the jump). On one draw, `check_init.py`
  reproduces cleverly's own `initial_estimates` to 1e-6 on all 12 levels, so the emulation is the
  engine's.
- **Path sensitivity of the P1 walk** (`path.py`, `path.out`, `path.csv`). This covers 24 draws.
  It refits the P1 configuration twice more: with `step_size=0.05` (a different path under the
  same stopping rule and forms), and with `tol` divided by 4 (the same path, stopped later).
- **P3 power** (`p3sim.py`, `p3sim.out`, 160 draws; `p3clev.py`, `p3clev.out`, 640 more draws of
  the cleverly side). These ran on fresh seeds (900000+r, 800000+r) that the phase never uses.
- **Seeds** (`seeds.py`): every declared seed at the declared counts.

## Findings

**B1 (blocking). The P1 reading cannot pass at 2e-3 on every estimate and every draw, so its
failure would say nothing about the walk.**

The deviation itself is right, and the source confirms it. In `R/getHazEstimate.R:121-129`
concrete fits `BaseHazCox` as `Surv(time, event == j) ~ Z` (the treatment alone) for every
hazard, including censoring. It takes `basehaz(BaseHazCox, centered = TRUE)` and differences it
onto the grid. At lines 165-166 it multiplies that baseline by
`predict(HazFit, newdata, type = "risk")` of the *selected* model. `ConcreteCoxHazard`
(`continuous_survival_concrete.py:238-273`) is that construction, and the nonzero witness
(`test_continuous_survival_concrete.py:122-143`) pins it. What the source does not support is the
claim at `continuous_survival_concrete.py:37-44` that 2e-3 "covers" the unmirrored forms. Three
measured facts:

1. **The plug-in forms alone exceed 2e-3** (`forms.out`). Over 100 draws, the largest
   |concrete form − cleverly form| on the initial risks is 5.6e-3, for control, cause 2,
   t = 2.32. The other cells reach 5.3e-3, 4.6e-3 and 3.95e-3. The *mean* signed gap in that
   cell is −2.0e-3, so about half of all draws exceed the tolerance in that cell alone. Taken one
   at a time, the after-jump accumulation (`R/getEIC.R:50`, `F.j.t <- cumsum(haz * TotalSurv)`
   with `TotalSurv = exp(-cumsum)` from `R/getHazEstimate.R:176`) reaches 1.0e-2, and
   $e^{-\Lambda}$ against the product limit reaches 4.4e-3. They partly offset. The gap is
   $O(\sum d\Lambda_j\,d\Lambda)$ per unit. It is heavy-tailed because units with a large
   interaction risk score carry large jumps. Targeting does not remove it. Both walks solve score
   equations whose leading term, $\sum c\,(dN - Y\,d\Lambda)$, does not depend on the plug-in
   form. So the targeted hazards nearly agree, and the plug-ins then differ by the same form
   functional. **[derivation]**
2. **The P1 walk depends on its path at the 1e-2 scale** (`path.out`). On 24 draws, halving only
   the first step size, with the same forms and the same stopping rule, moves the largest of the
   18 estimates by a median of 4.2e-4 and a mean of 1.2e-3. Five of 24 draws exceed 2e-3, and one
   reaches 1.10e-2. Stopping later (`tol / 4`) moves it by at most 5.5e-4, so the gap comes from
   the path and not from the stopping slack. The P1 initial fit is badly off (the
   treatment-only baseline under interaction coefficients). The walk takes a mean of 27 steps,
   with a maximum of 54 here and 108 in `p3sim.out`, and different routes to $P_n D^* \approx 0$
   land on different plug-ins.
3. **concrete's walk is not cleverly's walk in more than the three named ways.** Besides the
   forms in point 1 and the all-cause survival rows in the stopping check (`R/getEIC.R:101-111`
   adds `Event = -1` rows; `R/doTmleUpdate.R:125-131` stops on every row), there are four more
   differences:
   - concrete never regrows its step: `WorkingEps <- WorkingEps / 2` (`R/doTmleUpdate.R:108-111`)
     is the only change. cleverly doubles back up to 0.1 after each accepted step
     (`src/cleverly/survival/_chunked.py:288-289`).
   - concrete's tilt is $d\Lambda\,e^{x}$ (`R/doTmleUpdate.R:193`). cleverly's is the
     multinomial-logistic tilt (`src/cleverly/survival/_targeting.py:415-445`).
   - concrete's censoring retention in the weight is `exp(-cumsum)` (`R/getHazEstimate.R:179`).
     cleverly's is the product limit (`src/cleverly/survival/engine.py:1547-1551`).
   - concrete accepts a step that leaves the norm unchanged; cleverly does not
     (`_chunked.py:284`). This one is trivial.

   Point 2 shows that a different step schedule alone moves estimates past 2e-3 on about one
   draw in five.

Over 500 draws and 18 targets, the reading's statistic is a maximum. Points 1 and 2 each push it
past 2e-3 by themselves.

*Fix (before the run).* Split P1 into a tight check of what can be mirrored and a loose or
reported check of what cannot:

- **P1a, gated: initial plug-ins in concrete's form.** On the Python side, compute concrete's
  g-computation form from the fitted `ConcreteCoxHazard` models and the same grid: $e^{-\Lambda}$,
  and $F_j = \sum S(u)\,d\Lambda_j(u)$. `forms.py` shows the twenty lines. Record it as a column
  (say `initial_concrete_form`) and read `max |initial_concrete_form − concrete initial_estimate|`
  against about 1e-5. concrete's `initial_estimate` is already its `gcomp` row
  (`run_concrete.R:159, 163`). On untied continuous times, the `coxph` and `CoxHazard`
  coefficients and the Breslow jumps agree far below that. This check pins the hazard mirror, the
  `nocenter` rule, the grid and the time alignment. Those are exactly what the brief's "look first
  at `max_abs_initial_difference`" is trying to read, but without the form gap mixed in.
- **P1b: targeted estimates, read as a distribution, not a maximum.** Report the max. Gate (or
  only report) the median over draws of the per-draw max |Δψ| and the share of draws within a
  stated bound. Restrict it to draws where both walks converged, and give that count. Without a
  concrete pilot, I recommend P1b reported only, with the expectation written down in advance
  (cleverly's own step-halving proxy: median about 4e-4, tail to 1e-2). With a 20-draw P1-only
  pilot on its own seeds (for example `stream_seed(STUDY, "concrete-pilot", "p1_parity", r)`,
  about 1 to 2 CPU-hours locally), the bound can be declared from data.
- Correct the docstring (`continuous_survival_concrete.py:37-44`) and the brief's
  "Declared readings" to list all the unmirrored forms of point 3. Update the synthetic-rows tests
  (`test_continuous_survival_concrete.py:240-277`) to the new readings, with a mutation control
  that moves `initial_concrete_form` by 1e-4 and turns P1a red.

The plan's "about 1e-3" came from PyTMLE's grid and tolerance difference (`X91-sources.md` 8.8,
relayed). That figure does not carry to a factual-tilt walk from a misspecified start with a
different step schedule.

**S1 (should-fix). The readings ignore how many pairs they read.** `parity`
(`continuous_survival_concrete.py:423-451`) and `verdicts` (`:515-559`) pass on whatever subset of
draws both sides fitted. A P1 run where concrete failed on 400 of 500 draws would pass on the
other 100. Give each verdict a minimum paired count (for example, at least 95% of 500, and
otherwise `incomplete`), and put `fits` in `verdicts.csv`.

**S2 (should-fix). `--publish` can publish a mixed run from a reused scratch directory.**
`write_inputs` writes `samples.csv.gz` only if it is absent (`run_phase.py:69-79`) but rewrites
`truth.csv` and `seeds.csv`. `run_reference` skips R whenever `concrete.csv` exists
(`run_phase.py:121`). Suppose someone runs the brief's smoke and the declared run with the same
`--output`. The publish check (`run_phase.py:192-193`) looks only at `--replicates`, so the run
would fit 500 Python replicates, reuse the smoke's 2-replicate `concrete.csv`, and publish
verdicts on 2 paired draws. The brief uses two directories, so this is a guard and not a live
bug. Write the replicate count into the scratch directory and refuse a mismatch. Also check
before publishing that the concrete rows plus `failures.csv` account for every declared
replicate.

**S3 (should-fix, before the artifacts land). The replay refits in the fast tier at 1e-9.**
`test_the_first_draw_of_each_cell_refits_to_its_committed_rows`
(`test_continuous_survival_concrete.py:344-361`) refits draw 0 of all three cells, about 50 s
with P1 near 18 s and P3 near 22 s. It uses `rtol=1e-9`, and the P2 refit goes through the default
library (cross-fitted, with saga lasso members). `testing-strategy.md:15-16` says the fast tests
"do not refit committed study replications". `CLAUDE.md` also requires tolerance to rounding
changes from floating library versions. I recommend one of two fixes. Keep the refit of P1 alone,
which uses no saga, at `rtol=1e-6`. Or drop the refit and rely on the hash gates and the
table-from-rows test, which is what the fast tier's contract is.

**S4 (should-fix). The P1/P3 budget estimate is optimistic. Read the smoke per cell.**
concrete's `getIC` and `updateHazard` build $T \times N$ matrices per target and per cause on
every trial step (`R/getEIC.R`, `R/doTmleUpdate.R`). The factual walks here take a mean of 26 to
30 accepted steps, with tails past 100 (`p3sim.out`). concrete never regrows its step, so it will
probably take more. The brief's 30-60 s per fit could easily be 2 to 5 minutes. A smoke of 2
replicates will not show the tail. Run the smoke at 4 to 6 replicates and read `mean_seconds`
and `mean_steps` per cell. Hold the full run if the projected R time exceeds about 60 CPU-hours.

## Notes

**N1 (P3: power is adequate, and the reading is not trivially guaranteed).** In P3,
`ConcreteCoxHazard("treatment")` equals the Breslow fit (`test_...:114-119`), so cleverly-factual
is concrete's estimator apart from the walk differences of B1, point 3. On 160 draws its
standardized bias on the declared target is 2.01, with coverage 0.49 and an initial bias of
0.059. At 500 draws the lower bound is about 2.0 − 1.645 × 0.077 ≈ 1.87, far above 0.2. The
cleverly default (`tilt="all"`) gave −0.022 on 640 draws (SE 0.040) and 0.151 on 160 draws (SE
0.079), about 0.01 pooled. The registered double-robustness cell `treated_c1__mechanism_correct`
reads 0.041 on 4,800 draws (`tests/canonical/continuous_survival/properties.csv`). At 500 draws
the cleverly reading passes when $|\hat b| < 0.2 - 1.645 \times 0.045 \approx 0.126$, so with a
true value near 0.02 to 0.04 it passes with probability about 0.97 to 0.99. Neither side is
automatic. The concrete side fails if concrete's tilt is all-unit (the very mutation the reading
exists to detect), and the cleverly side fails if its true standardized bias passes about 0.13.

**N2 (P2 reported only: agreed).** Every selected model in concrete takes the treatment-only
baseline (`R/getHazEstimate.R:121-129`), and the factual tilt is not doubly robust. So P2's
concrete fit is expected to be biased much as in P3, not unbiased as plan 2.6 predicted. Making it
reported only is the right call. Note that P2 is the most expensive R cell (10-fold, two-member
library) and will mostly restate P3. It is worth keeping as a plan cell, but if the budget from S4
is tight, it is the one to shrink.

**N3 (seeds are distinct).** Draws use `stream_seed(STUDY, "concrete", cell, r)`
(`continuous_survival_concrete.py:175-179`). R groups use
`reference_seed(STUDY, "run_concrete.R", "*", r)` (`:182-184`), which is
`stream_seed(STUDY, "reference", …) % 2**31` (`tests/studies/evidence/seeds.py:83-91`). These
labels collide with no other analysis of the record: those use `"pilot"`, `"property_sample"`
and `"reported"`, and no other runner of this study is named `run_concrete.R`. At the declared
counts: 1,500 distinct sample seeds and 500 distinct group seeds, disjoint from each other, from
`replicate_seed` of every registered scenario for r < 3,000, and from the record's `seed` and
`resampling_seed` (`seeds.py`). The study has no `PILOT_SEED`. Its pilots use
`stream_seed(STUDY, "pilot", …)`. The fixture seeds in the unit tests (20261119 and 7) feed only
`law.sample` in tests.

**N4 (every file the run writes is committed by `--publish`).** `publish` writes
`replicates.parquet`, the four tables, `failures.csv` when any fit failed, and `manifest.json`
under `SCRATCH/artifacts` (`run_phase.py:142-178`), and `--publish` copies that directory whole
(`:203-206`). That matches the brief's list. The manifest hashes every artifact
(`sha256`), the three gated reference sources (`reference_sha256`, keyed from the repository
root, as `test_canonical_runner_parity.py:336-372` will require once a manifest exists), and the
four phase modules (ungated, as `CLAUDE.md` says). The R package versions go into the manifest
from `concrete-versions.txt`. Two minor points. `iterdir` would also copy a stale file left in
`SCRATCH/artifacts` by an earlier run. A `failures.csv` committed by one publish would survive a
later publish that had none. Clearing `HERE`'s artifact names before copying fixes both.

**N5 (the R runner follows the comparator conventions).**
- The three concrete calls run inside `study_stage("concrete", …)` (`run_concrete.R:138-147`).
  The `stop()`s in `truth_for`, `pick` and `curve_for` (`:73, 80-85, 93`) are contract checks
  outside the stage, so they are fatal, which is right for a runner bug.
- The runner passes the shared contract checks: schema prefix, three paths, a refusal that names
  a replication, and the worker check.
- Prediction bounds match. concrete floors $g \cdot S_c(t^-)$ at `MinNuisance`
  (`R/getInitialEstimate.R:42-51, 64-81`), and the runner passes `5 / sqrt(n) / log(n)`
  (`run_concrete.R:135, 141`). That is cleverly's `"auto"` floor on $\pi\,S_c(u^-)$
  (`engine.py:771-775`). Neither clips $g$ otherwise.
- The runner's reference rows and the Python checkpoints are read with
  `float_precision="round_trip"` (`continuous_survival_concrete.py:405`, `run_phase.py:109`).
  The harness writes with `write.csv` (15 significant digits), as every runner does, which is
  harmless at these tolerances.
- The replay test gates the Dockerfile, runner and harness hashes through
  `provenance-revisions.md` (`test_...:311-322`).
- One watch item: `R/doTmleUpdate.R:106` calls `browser()` when the new norm is `NA`. Under a
  non-interactive `Rscript` that should fall through, but if a worker stalls with no output, look
  there first.
- One design choice: a group is one replicate spanning all three cells
  (`run_concrete.R:179-182`), so a concrete failure in P2 (the most failure-prone cell) also drops
  that replicate's P1 and P3 rows. With S1's count in the verdict this is acceptable. It is worth
  one line in the brief.

**N6 (the test-side patches cannot leak).** `logistic_only` is a `mock.patch.object` context
manager (`continuous_survival_concrete.py:286-298`). It restores on exit, including on an
exception, and it is local to the process (pytest-xdist workers and joblib workers are separate
processes). The engine looks up `_logistic_candidates` as a module global at call time
(`engine.py:275, 938`), so the patch reaches both the fit and the cost count, and nothing else.
`ConcreteCoxHazard` lives in `tests/` and passes the engine's `_clone`
(`test_...:146-150`). The diff touches no file under `src/`.
`test_the_treatment_library_is_the_logistic_alone_inside_a_parity_fit` (`test_...:180-185`)
confirms the one-member selection and that the registered engine is unchanged. An unpenalized
sklearn logistic and `SL.glm` agree to about 1e-6 in $g$, which is negligible.

**N7 (the fast tier is unaffected while the artifacts are absent).** The replay tests skip on the
missing `manifest.json` (`test_...:292-294`). `test_every_file_a_runner_sources_is_hashed_by_its_own_manifest`
skips because the directory holds only `.py` and `.R` files. The line-endings glob finds nothing.
The new tests that do run cost about 2 s (one n = 300 fit) beyond text checks.

**N8 (`nocenter` cannot be checked here).** `ConcreteCoxHazard` assumes that `survival::coxph`
leaves 0/1 columns uncentered and that `predict(type = "risk")` centers by `fit$means` with those
entries at zero. I believe that holds for current `survival`, but I cannot run R here. P1a (B1)
turns a wrong assumption into a red initial check rather than a confusing P1 failure.

## Budget

As B1 changes it: P1a adds no fits. P1b reported only adds nothing. A P1 pilot, if chosen, costs
about 20 concrete fits plus 20 cleverly fits (1 to 2 CPU-hours). The declared run is unchanged at
1,500 cleverly fits (Python side about 4 CPU-hours; I measured 18 s per P1 fit, 4.8 s for P3
default and 17 s for P3 factual, single-threaded on this machine) and 1,500 concrete fits, whose
time S4 asks the smoke to measure per cell.
