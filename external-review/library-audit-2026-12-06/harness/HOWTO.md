# How to run a cell

The audit harness (row X145) measures one workload in a fresh, bounded subprocess and records
wall time split into learner time and library overhead, whole-process peak memory, fit counts
against `planned_fits`, and the environment. It judges nothing: rows read its records against
plan section 4's thresholds. Code only lives here; generated data and outputs are scratch.

## Setup (cloud session)

```bash
cd /home/user/cleverly-tmle && git checkout <pinned main commit>
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-<ID>        # put a "Scratch: $SCRATCH" line in your progress file or brief
```

Run every command below from the audit folder, so `harness` imports. The record names the
cleverly commit it ran against (`env.packages.cleverly_commit`) and whether the checkout was
dirty. Run the L0 cells also in a plain `dev` venv where a cell's verdict depends on the
`study` extra's caps (plan section 4).

## One cell

Write a spec and run it:

```json
{"cell_id": "X147-ate-R1", "route": "point_tmle",
 "data": {"family": "point", "n": 100000, "p": 100, "outcome": "binary"},
 "learner": "L1", "repeats": 3, "route_options": {"estimand": "ate"},
 "wall_budget_s": 3600}
```

```bash
$PY -m harness cell spec.json --out $SCRATCH/X147-ate-R1
```

It prints one line (`status wall learner overhead peak fits planned`) and writes
`record.json` beside the worker's `markers.jsonl`, `worker.log` and the per-call learner log.

Spec keys (defaults in brackets): `route`; `data` (`family` plus the generator's keywords);
`learner` (`L0` [default], `L0-donsker`, `L1`, `oracle`, `oracle-known`, `default`);
`route_options` ({}); `repeats` (3 warm fits after the cold one); `n_jobs` (1);
`blas_threads` (1: the BLAS and OpenMP variables of `guide/studies.md`); `catboost_threads` (4);
`thread_limit` (`"default"`, or an int for `cleverly.learners.thread_limit`); `seed` (0);
`wall_budget_s` (3600); `memory_budget_bytes` (13 GB, the harness's own stop);
`max_memory_bytes` (None, passed to the fit); `plan` (true); `profile` (false);
`catboost_iterations` (500; change it only in a declared probe, never in a verdict cell).

## The plan's cells for a route

```bash
$PY -m harness ladder --route point_tmle --data '{"family": "point", "outcome": "binary"}' \
    --groups R0,R1,n,p --options '{"estimand": "ate"}' --out $SCRATCH/ladder
$PY -m harness table $SCRATCH/ladder           # Markdown table for the evidence file
$PY -m harness exponent $SCRATCH/ladder --axis n --group n   # overhead exponent in n
$PY -m harness exponent $SCRATCH/ladder --axis p --group p
```

Groups: `R0` (100k x 100, L0), `R1` (100k x 100, L1), `R2` (100k x 300, L1), `n`
(10k, 30k, 100k, 300k at p = 100, L0), `p` (20, 100, 300 at n = 100k, L0), `threads` (L1 with
`thread_limit(4)`, and `n_jobs=4` with CatBoost on one thread), `default` (the default library,
one cold fit, recorded only). A rerun skips a cell whose `record.json` has the same spec hash
and a final status (`error` and `killed` cells run again), so a stopped ladder resumes;
`--rerun` forces them. Wall budgets: 3 h for R0, n and p; 5 h for R1, R2, threads and default,
so a fit past 4 h still reads as unusable. In those groups a cold fit past `warm_limit_s`
(1800 s) gets no warm repeats (`warm_skipped`): read its class from the cold fit and its
overhead from R0. The exponent fit reads its ladder by exact group, reports the local slope
between each pair of rungs (read the largest-rung one for growth), and refuses mixed learners.

R1 cells cost minutes to hours (pilot below): a cell expected to pass an hour goes to a runner
under a brief (plan section 5). Give the brief the spec files and the `ladder` command; the
runner keeps its session active with foreground sleep-and-check polling and relaunches the same
command after a restart, which resumes from the finished cells.

## Reading a record

| field | meaning |
| --- | --- |
| `status` | `completed`, `refused` (a `CapabilityError`), `rejected` (any other `CleverlyError`: a bad input or composition), `memory_guarded` (the library's own memory guard), `error` (any other exception: read `exception`), `memory_error`, `timed_out`, `memory_budget` (the harness stopped it), `killed` (died mid-stage with no final record, e.g. the OOM killer, or a broken worker pool); `unfinished_fits` lists a fit that was cut off, with its elapsed time, as a censored observation |
| `fits[k]` | `fit0` is cold (first call in the process: lazy imports, pool start-up); `fit1`.. warm. `wall`, `learner_seconds_union` (wall time covered by learner calls), `learner_seconds_sum` (summed; larger under `n_jobs > 1`), `overhead` = wall - union, `fit_calls`, `predict_rows`, `predict_proba_rows`, `peak_rss`, `peak_above_data` (bytes above the RSS after the data stage), `peak_above_data_in_designs` (that over `design_bytes`) |
| `warm` | median, min, max and IQR of the warm fits' wall, learner, overhead and peak above data: the verdict figures |
| `design_bytes` | 8 x n x (encoded covariate width + 1): the float64 design of a point route. A route with a wider design (histories, pooled stacks) sets `Workload.design_bytes` |
| `planned`, `counted_fits`, `planned_vs_counted` | `planned_fits` before the fit, and the fit calls the cold fit made |
| `stage_peaks` | whole-tree peak RSS per stage (`import`, `data`, `build`, `plan`, `fitK`, `report`, `plot`) |
| `shm_peak_growth` | growth of `/dev/shm` during the cell (joblib memmaps) |
| `env`, `worker_env` | host, cores, cgroup limits, package versions, cleverly commit; the thread variables the worker saw |
| `load` | load average during the cell and `other_processes_cpu_cores`; `loaded: true` (at 0.5 cores or more, flagged `LOADED` on the printed line) means another process competed: rerun before reading a time |

Under `n_jobs > 1` the learner union covers only the wall time when some learner ran, so
`overhead` there is wall time with no learner running anywhere, not the library's CPU cost;
compare `learner_seconds_sum` with the union to see the parallelism.

Peak memory is sampled every 0.2 s over the worker and all its children (psutil RSS; PSS under
`n_jobs > 1`, so shared pages count once), and each sample is assigned to a stage by the worker's
marker times. `peak_above_data` is measured from the tree's memory after the plan stage. A spike
shorter than that can be missed: a memory verdict near a threshold reruns with
`"poll_seconds": 0.05`. `tracemalloc` is never used.

## Writing a route

A route is a function `build(ctx) -> Workload` in your row's probes folder:

```python
from harness.routes import Context, Workload

def build(ctx: Context) -> Workload:
    import cleverly
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design))
    effect = study.identify(cleverly.ATT())
    kw = dict(outcome_learner=ctx.learner_for(binary=True),
              treatment_learner=ctx.learner_for(binary=True), random_state=ctx.random_state)
    return Workload(plan=lambda: effect.planned_fits(**kw), fit=lambda: effect.estimate(**kw),
                    report=lambda r: r.summary())
```

Name it in the spec as `"route": "../../rows/X147/probes/att_route.py:build"` (relative to the
audit folder). `ctx.learner_for(binary)` returns the cell's classifier or regressor, already
instrumented; `ctx.options` is the spec's `route_options`. Clone nothing yourself: the library
clones. Build the learners into the fit only through `ctx`, so their calls are timed.

## The data

`harness.data.make(family, n=..., p=..., ...)` returns `(frame, truth)`. Families: `point`
(binary, three-arm or continuous treatment; binary, continuous or bounded outcome; moderate or
weak overlap; `clusters=`; `missing_outcome=`; `big_category=` adds a 1,000-level column),
`longitudinal` (5 nodes, 10 time-varying per node, retention indicators), `discrete_survival`
(20 intervals), `continuous_survival` (distinct times), `mediation` (binary or five-column
mediator). Covariates: 70% continuous AR(1), 20% binary, 10% categorical with 5 to 50 levels
(`categorical="codes"` stores them as integer codes, for routes that do not read categorical
columns). At p = 100 the encoded design is 355 columns wide. `truth.values` holds the
population truths (Monte Carlo over 1M fresh rows, SEs in `truth.mc_se`), `truth.sample_values`
the same over the sample's own covariates, `truth.design` the design keywords, and
`truth.nuisances` the exact g and Q.

## The learners

`L0`: least squares or logistic regression on the design's first five columns, no family
marker, so it takes CatBoost's (adaptive) route at near zero cost. `L1`: CatBoost, 500
iterations, depth 6, seed 0, 4 threads. `oracle`: the law's exact Q and g, found by the row key
`x001` and the treatment column; point routes with `n_jobs=1` only (it raises
`OracleLayoutError` on a design it cannot read). `L0-donsker` and `oracle-known` declare a
family marker, for label checks only. Every learner a cell uses is wrapped by
`learners.instrument`, which mirrors the fit keywords, estimator type and markers the library
reads; `python -m harness wrappers` checks on every composition in `compositions.py` that the
wrapped and bare learners read the same and give identical `to_frame()` output.

## The composition fuzzer (C4)

**Pending re-review** of the review-2 fixes (X145): learners the method would ignore are
dropped and the attempt retried, the timeout is a `BaseException`, the library's own support
classification is recorded per fit, and the listing gained available-but-refused,
non-finite estimates, classifier failures and never-fitted methods. Read its listing as
provisional until `rows/X145/progress.md` says the re-review passed.

```bash
$PY -m harness fuzz --out $SCRATCH/fuzz [--only point-bin-bin,long-codes] [--n 600] [--timeout 120]
```

Every case (a law and its design) x every estimand it can state x every method
`available_methods()` names x eight option sets (`default`, `cross_fit=False`,
`simultaneous=True`, `q_bounds` from the observed range for a non-binary outcome,
`n_bootstrap=20`, `fluctuation="linear"`, `repeats=2`, `n_jobs=2`) gets one line of
`fuzz.jsonl`: identify, availability, `planned_fits` and `estimate` outcomes (fit, refused with
the error class, refusal reason and message, crash with the innermost cleverly frame, or
timeout), learner calls and fits made, the library's support classification, each estimate's
label, and whether `summary()`, `to_frame()`, `plot()` and the facades' `capabilities` ran.
`fuzz.md` lists crashes, fits of methods marked unavailable and refusals of methods marked
available, `planned_fits` and `estimate` disagreeing, refusals after learner work, results with
no or non-finite estimates, classifier failures, surfaces that raised and methods never fitted,
then tabulates every refusal. A rerun resumes after the last finished case. The grid is partial
(the `fuzzer.py` docstring names what it leaves out). Read the lines for your surface
(`grep '"case": "long-codes"'`, or by `method`); extend `CASES` and the estimand table in your
probes rather than in this file.

## The support cross-check (C5)

**Pending re-review** of the review-2 fixes (X145): fitted labels now join the library's own
classification record (exact row ids), and capabilities are tabulated. Its static sections
(rows, studies, grid, matrix, red-row dispositions) can be read now.

```bash
$PY -m harness crosscheck --out $SCRATCH/cross [--fuzz $SCRATCH/fuzz/fuzz.jsonl]
```

Joins the support rows, the study register (with each study's publication policy and red rows
and their dispositions), the validation grid, the implementation matrix and the source lines
that write `"supported"`; with `--fuzz`, also every fuzzer fit that read `supported` and the
evidence it named. It runs against the cleverly checkout the venv imports (it reads that
checkout's `tests` package). `crosscheck.md` lists what does not line up; X182 owns the
reading.

## The TMLE against one-step ladder (C2)

```bash
$PY -m harness onestep --out $SCRATCH/onestep            # 4 rungs x 200 replicates
```

Its design review passed for one scope only: binary treatment and outcome, the ATE, the mean
submodel, `cross_fit=False`. Cite it for nothing else (`onestep_ladder.py` docstring). It perturbs the law's exact nuisances by a fixed smooth direction times
c n^-0.4, fits the library's point TMLE and the one-step on the same nuisances, and fits the
slope of log median |TMLE - one-step| against log n; the plug-in and a mutated clever
covariate are the controls that must fail. `report.json` holds the slopes, their 99%
intervals, verdicts and margins.

## Rules

- Verdict figures are warm medians of at least 3 repeats; profiling runs (`"profile": true`)
  are separate from timed runs.
- Delete `$SCRATCH` when the row has committed its tables; never put data or records in
  `/mnt/project-files` or in this repo.
- Never change a threshold, law or cell to make a check pass (plan section 6).
