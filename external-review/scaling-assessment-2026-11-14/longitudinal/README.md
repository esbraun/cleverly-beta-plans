# Longitudinal, structural and dose-response scaling probes

Source: cleverly-tmle HEAD `619ce112172e11698c4774d752b4f627cad3ffda`, read-only.
Protocol: `../protocol.md`. Shared dependency/environment record is owned by the parent assessment.
All probes use seed 20261114 and fresh subprocesses; 120 seconds and 5120 MiB are the large-case ceilings.
RSS includes imports and fixture creation; `operation_s` excludes those phases. Process wall time includes them.
The first smoke runs used a 10-second whole-process ceiling. Imports alone consumed roughly 6–10 seconds
under concurrent work, so these timeouts say nothing about operation scaling. Two smoke loops overlapped
one another briefly, as well as the point-estimator job. Their raw records are retained; this note overrides
their incomplete concurrency labels. The initial `long_tmle` smoke also overlapped the point-estimator job.
The `hazard` smoke emitted its operation record before the process budget killed teardown: it remains a timeout.
Under the coordinated token a later IPSI smoke also reached 30 seconds before import completed.
An import-only 15-second faulthandler dump was then added to the probe. A completed SurvivalDRTMLE run
captured `importlib.source_to_code` during the package's summary imports at 15 seconds, and eventually
reported 0.451 seconds for fitting versus 26.347 seconds for the whole process. Bytecode stays disabled;
process startup and operation timings must remain separate. Corrected remaining small smokes use 45 seconds.

Run from any directory:

```bash
/workspace/scaling-venv/bin/python /workspace/cleverly-beta-plans/external-review/scaling-assessment-2026-11-14/longitudinal/run_bounded.py --case long_tmle --n 100000 --seconds 120
```

Each command appends a JSON row and keeps stdout/stderr. No source file or registered artifact is modified.
`PYTHONDONTWRITEBYTECODE=1` and five common BLAS/OpenMP thread variables set to 1 are enforced by the runner.

## Harness corrections, retained as separate attempts

- SDR has unbounded transformed pseudo-outcomes. Binomial GLM is inappropriate for that regression;
  the corrected probe passes `pseudo_learner=LinearRegression()`.
- SequentialGComputation, SequentialIPW and ParametricGFormula require in-sample parametric fits;
  the corrected probe uses `n_folds=1` and the package's GLM mechanism. These are separate configurations
  from cross-fitted targeted estimators. SequentialIPW takes no outcome learner.
- SurvivalCTMLE estimates its candidate mechanisms internally and refuses supplied mechanism learners.
- SurvivalDRTMLE takes its own fixed binned kernel smoother and refuses point-DRTMLE reduced regressions.
- These are benchmark configuration errors/refusals, not estimator performance failures.
- ParametricGFormula additionally needs `covariate_types={'L2':'normal'}` to draw this nonbinary
  time-varying covariate; the Gaussian conditional law is part of its declared model. Its GLM learners
  must use the automatic family (`GLM()`), since each modeled response selects its own family.

## Fixture dimensions and defaults

All subjects are independent, all observation weights are one, there are no clusters, the estimators
use one split repetition, and no full-refit bootstrap is requested. Censoring is absent from the
end-of-study fixtures and present in the discrete survival generator. There are no missing baseline
covariates. These probes do not measure many-covariate, many-cause, large-cluster or bootstrap ladders;
their operation counts and allocations are analyzed separately in `source-audit.md`.

`long_*` uses `make_longitudinal(n, censoring=False)`: 2 baseline covariates, 2 binary decisions,
one time-varying L2, one binary outcome and two static regimens, giving 3 reported targets.
The data law has time-varying confounding and a nonlinear tanh term. Targeted paths use explicit
binomial GLM/logistic regression, 3 outer folds, linear pseudo regression and `simultaneous=False`.
SNMM additionally uses linear regression for residualized blips and reports its coefficient targets too.
ParametricGFormula uses the documented default 10 simulation draws and 10 derivative draws.

Discrete survival uses `make_point_survival(n,n_times=2)`, baseline treatment, 2 baseline covariates,
2 grid times, two static plans and six risk/contrast targets. The wide container has n subjects;
the metadata records expanded at-risk person-time rows separately. Hazard, collaborative and drift
variants are separate public calls.
The collaborative probe uses 3 selection folds (default 5) and3 outer folds (the direct class defaults 1,
while the study facade defaults 10). These fold choices define the measured configuration; changing them
is not an equivalent optimization. SurvivalDRTMLE uses 3 outer folds and its unchanged fixed smoother.

`learned` uses `LTMLE(LearnedRegimen())` with outer-fold rule learning, `msm` adds a known intercept+
duration working model over two regimens, and `mtp` changes both continuous doses by +0.2, with explicit
10 density bins. Fixing bin count here is an intentional nuisance configuration, not the growing default.

`dose` uses 4 baseline covariates, Gaussian continuous dose, binary nonlinear outcome, three dose points,
one bandwidth fraction .25, 3 outer folds, default quadrature resolution and 10,000 simultaneous draws.
The default density bin count grows as max(20,ceil(2*n^(1/3))).
`dose_fixed` keeps the same target doses, bandwidth and quadrature resolution while explicitly setting
10 density bins. This is a distinct nuisance model, not an equivalent replacement for the growing default.
The `--times` flag changes the discrete-survival grid size (default 2); larger grids are diagnostic dimension
probes and must not be compared as if they were identical analyses.

Default LTMLE/SDR/IPSI/SNMM nuisance learning uses 10 outer folds and 5 learner folds. The ensemble has
200 boosting iterations, 300 random-forest trees, and a lasso candidate that itself cross-validates.
The explicit learner path does not measure this default. Default simultaneous bands add 10,000
multiplier draws; turning them off changes reported simultaneous inference, so it is not an equivalent
efficiency fix. Repeated splits and full-refit bootstrap multiply fits and must be budgeted separately.
