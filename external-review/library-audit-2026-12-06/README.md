# Adversarial library audit, 2026-12-06

Rev 8, 2026-12-06

Eric asked (2026-12-06 19:59Z) for a broad, adversarial sweep of everything cleverly-tmle ships:
each estimator, refutation, sensitivity analysis and plot. The sweep finds (1) functionality that
is broken or does not match what the docs, support labels or catalog promise, and (2) slowness or
memory use that makes a method unusable at real scale: 100,000+ rows and 100+ features, with a
scalable nuisance learner such as CatBoost where the method takes one. It is fanned out over many
threads, each narrow enough to do a thorough job, as a new set of rows and the first priority.

This file is the plan: what each audit checks (by method type), how audits run within the
project rules, how findings are filed and fixed, and where the rows sit in TRACKER. The exact
roster is [roster.md](roster.md). [symbol-map.md](symbol-map.md) assigns every documented or
exported public symbol, every public method of a result, facade or study class, every
`refute()` test and every source module to one row; [symbol_map.py](symbol_map.py) generates it
and fails if anything is left unassigned. The plan reviews and their remediation are in
[plan-review-1.md](plan-review-1.md) and [plan-review-2.md](plan-review-2.md).

## Contents

1. [What counts as a finding](#1-what-counts-as-a-finding)
2. [The common checklist (every row)](#2-the-common-checklist-every-row)
3. [Checklists by method type](#3-checklists-by-method-type)
4. [Scale protocol: reference workloads and thresholds](#4-scale-protocol-reference-workloads-and-thresholds)
5. [How an audit row runs](#5-how-an-audit-row-runs)
6. [Filing and fixing findings](#6-filing-and-fixing-findings)
7. [The scaling rows X136 to X143](#7-the-scaling-rows-x136-to-x143)
8. [IDs, waves and TRACKER placement](#8-ids-waves-and-tracker-placement)

## 1. What counts as a finding

A *promise* is anything a user can read: a docstring, a user-guide or technical-reference page,
a tutorial, the implementation matrix, a support row in `src/cleverly/_support_rows.py`, the
label an estimate prints, `available_methods()` and `capabilities`, a summary sentence, a refusal
message, or a documented warning. The audit measures shipped behavior on cleverly-tmle `main`
against those promises. An item the roadmap lists as not yet built is not a finding, provided it
refuses cleanly.

| severity | meaning |
| --- | --- |
| blocker | a wrong number that reads `supported` (wrong estimand, wrong sign, bias or interval failure confirmed beyond Monte Carlo error); a `supported` label with no registered evidence for that composition; a crash or wrong refusal on the documented default path; mutation of the user's frame; a default configuration that runs out of memory at R0 or R1, whatever it states beforehand |
| major | a wrong number that reads experimental; a well-posed unsupported composition that silently returns an approximation to another estimand instead of refusing (CLAUDE.md); a crash on a documented option or a likely input; a scale threshold breach (section 4); an unusable default with no up-front cost statement (section 4); `planned_fits` or `planned_refits` off by more than 2x; a memory guard that lets a fit die or refuses one that fits |
| minor | an inconsistent argument, name or result surface across siblings; an unhelpful or leaky error (a raw NumPy or scikit-learn exception on a likely input); warning spam; a stale docs sentence |
| nit | wording, cosmetic plot defects |

Each finding also carries a class: `correctness`, `label`, `refusal`, `crash`, `time`, `memory`,
`api` or `docs`.

## 2. The common checklist (every row)

Every row runs these seven sections over each symbol, module and result family it owns. Its
`coverage.md` gives each item a verdict: pass, finding id, or not applicable with the reason.
Each check is marked **exact** (must hold to numerical tolerance) or **asymptotic** (judged within
k standard errors, or against `repeat_spread`, with k stated before the run).

**C1. Promise inventory.** List every promise for the surface (sources above), one line each,
with the check that tests it. Read the support rows and the implementation-matrix line of each
family, and run the row's tutorials (roster). A promise with no check is a gap to close in this
row.

**C2. Correctness against the promise.**
- Known-truth checks on the shipped datasets' truths and the committed study laws
  (`tests/studies/_*_law.py`), at a size where Monte Carlo error is small next to the effect
  (asymptotic).
- Exact identities with oracle nuisances: X145 provides oracle learners that compute the true
  regressions from X. With them, the estimate equals the closed form computed by hand in the
  probe, and the targeted fit solves its efficient-score equation to the promised tolerance.
- TMLE against one-step on the same nuisances, with converging nuisances only, on a correctness
  ladder of its own (asymptotic; never judged at one n). X145 builds this check once for every
  row, and its design passes a statistical review before any row relies on it. Requirements: the
  difference must be second order under correct code; at least two deliberate-mutation controls
  that change the solved score (the fluctuation skipped; the control-arm term's sign flipped in
  the clever covariate) must leave a first-order difference and fail; the margins between the
  fail line and both the expected and the control slopes are stated and are at least 3 Monte
  Carlo SE; a control that passes invalidates the harness, a clear real failure stays a failure,
  and a real or control slope inside the band is inconclusive, never a pass. Starting design from plan reviews 2
  to 7: both oracle nuisances perturbed by a fixed smooth function times n^-0.4 on the link scale,
  the outcome perturbation in opposite directions in the two arms (so the flipped control's
  first-order difference cannot cancel; X145 asserts the perturbation has a nonzero weighted
  mean, so the plug-in ATE bias is not zero by construction), amplitude about 3 one-step SE of plug-in bias at
  n = 64k; ladder 1k, 4k, 16k, 64k with 200 replicates; the slope of log median
  |TMLE - one-step| against log n, bootstrap SE over replicates, fail line -0.6 (expected -0.8
  or steeper; controls about -0.4); the same bounded propensity in both estimators. With L0 or
  L1 on either nuisance the difference is reported, not judged: a misspecified nuisance gives the
  two estimators different limits or influence functions, so the ratio does not shrink.
- Invariances (exact) run only where they hold: explicit folds keyed to unit ids and permuted with
  the rows, and the deterministic L0 or oracle learner, never CatBoost (column-order and
  scale-sensitive). Row order, column order, a non-default pandas index, arm relabeling,
  `float32` and integer dtypes, string, boolean and dotted column names; symmetries (an ATE of
  (a, b) is minus that of (b, a); ratios invert). An added noise or duplicated covariate and
  outcome shift and scale are asymptotic checks.
- Path agreement (exact): the study API and the direct class, `summary()`, `to_frame()` and
  attributes, a `save()` then `load()` round trip, `n_jobs=1` against `n_jobs=4`,
  `keep_learners=True` against `False` (it "changes no reported number"), and a small explicit
  `max_memory_bytes` that forces the chunked path against an unconstrained run (it "sets how a fit
  runs, never what it returns"). A fixed `random_state` repeats bit for bit on one machine.
- A nonzero witness for every term that vanishes at the truth (CLAUDE.md "Scientific changes"):
  at least one law where each sign, mask, guard or counterfactual block matters.
- Monte Carlo smoke, at most 200 replicates at n up to 2,000, with a learner whose cost is capped
  (L0, oracle, or CatBoost at 100 iterations). Alarm rule, fixed now: coverage below 0.90 at
  nominal 0.95, or |bias| above 4 Monte Carlo SE and above 0.1 outcome SD. An alarm is not a
  finding: it is confirmed by a declared study under `guide/studies.md`, never by a bigger smoke,
  and moves no verdict until then.

**C3. Input edge cases.** n below the fold count; a treatment level absent from a fold; 1%
treated; near-violations of positivity and perfect separation; constant, duplicated and collinear
covariates; NaN, `pd.NA` and inf in covariates, treatment, outcome, weights and times; a category
seen only in a held-out fold; a 1,000-level categorical; object, string, boolean, pandas
categorical and nullable (`Int64`, `boolean`) columns; polars, Arrow-backed pandas and
`pyarrow.Table` inputs (promised in `docs/user-guide/data-design.md`); string and boolean
treatment labels; non-string and dotted column names; a bounded outcome at its bounds; an all-zero
or constant outcome; tied, zero and negative times; no events; zero, negative and extreme weights;
clusters of size one and a single giant cluster; unsorted and duplicated panel ids; p > n.

**C4. Errors and refusals.** Each unsupported but well-posed composition refuses explicitly and
names what is missing, before any expensive work, and `planned_fits` raises the same refusal.
X145's composition fuzzer enumerates support rows, `available_methods()`, estimands and an option
grid: every composition must fit or refuse with a named `Refusal`, and the row reads the fuzzer's
output for its surface. Errors are the documented types (`CleverlyError` and its subclasses,
`Refusal` reasons). Promised warnings fire once and only when their condition holds; count
warnings on the reference workload.

**C5. Support-label honesty.** Start from X145's automated cross-check of support rows against
the validation grid, `available_methods`, `capabilities` and the implementation matrix. Each
estimate's label matches its support row and registered evidence; it moves correctly when a
condition applies (the cluster floors, below 40 clusters, in-sample adaptive fits under B2, a
declared learner family); summary text agrees with the label; no composition reads `supported`
without a registered row. CatBoost carries no family marker, so it reads adaptive; the reference
workload checks that B2 path.

**C6. Scale.** The cells of section 4: wall time split into learner time and library overhead,
peak memory and copies of the largest design, the n and p exponents, `planned_fits` against
counted learner calls, memory guards, `n_jobs`, checkpointing, `thread_limit`, and the usability
class of every default configuration. A chokepoint already in an X136 to X143 scope is reported
there (section 7), not filed again.

**C7. API consistency.** Argument names and defaults match sibling methods (`random_state`,
folds, `ModelSpec` learners, `keep_learners`, memory limits); the result surface matches its
siblings (`summary`, `to_frame`, `plot`, the facades, `capabilities`); `repr` and error text name
the user's columns; no global state changes (NumPy's global RNG, warning filters, matplotlib
rcParams and open figures, thread pools left resized).

## 3. Checklists by method type

Each row adds the items of its type to the common checklist. An identity marked asymptotic below
is judged within k SE as in section 2; a shape property (monotone, bounded, summing to one) is a
finding only where the docs or the code promise it (for example `isotonic_moves`).

**T1. Point-treatment TMLE and its targets** (means, ATE, RR, OR, multi-arm, ATT/ATC, PAR/PAF,
missing outcomes, CDE, known mechanisms, two-phase, case-control, trials, weights, clusters,
replicate designs).
- Each target's estimand matches its definition, checked exactly with oracle nuisances (ATT
  weights by treated rows; PAF is PAR over the mean); ratio intervals are built on the log scale
  and contain the point.
- Bounded and binary outcomes stay inside their range; the range-logit default (decisions,
  2026-11-12) applies to every unclustered binary mean and difference.
- Propensity truncation and its bounds are reported and applied as documented; the fluctuation
  options (`Targeting`, iterative, one-step, reduced) converge or warn.
- Cross-fitting and CV-TMLE: folds are disjoint and cover every row; with clusters, folds respect
  clusters; repeated splits combine as documented.
- Weights, clusters and replicate designs change the variance as documented, checked against a
  hand computation; the few-cluster floors apply per estimand.
- Two-phase, case-control and known-mechanism routes use the declared sampling or mechanism,
  never a learned one in its place (exact: perturb the learner, the estimate must not move).

**T2. Collaborative, doubly robust and adaptive variants** (C-TMLE, DR-TMLE, adaptive TMLE,
adaptive IPTW).
- The selection path is deterministic under `random_state` and reported; its size and cache are
  bounded or guarded; its fit count is stated before it runs.
- DR-TMLE's extra targeting steps leave the score equations it promises solved.
- Adaptive TMLE: the working-model projection, the pooling with external data and its support
  report match the technical reference; refusals outside the trial design.
- Auxiliary non-TMLE methods carry their role and redirect where the decisions say.

**T3. Riesz-representer TMLE.** Direct, analytic and provided representers; the provided one
refuses as documented; nested functionals of several stages; the representer's balance on the
dictionary (exact to the solver's tolerance); agreement with the analytic route on a known law
(asymptotic); dictionary width guards.

**T4. Stochastic and shift interventions** (MTPs, vector MTPs, boundaries, learned and tuned
policies, IPSI, categorical incremental, known stochastic regimes, `RiskRatioTilt`).
- The intervention maps each row as documented at the support boundary (exact): a shift past the
  support is truncated or refused as promised; piecewise policies cover the range.
- Density and density-ratio estimation: bins, the classifier route and their diagnostics; the
  support checks (`check_policy_support`, `check_incremental_support`) agree with the fit.
- IPSI at delta = 1 targets the observed mean (asymptotic; exact for the plug-in with fixed
  nuisances); a categorical incremental's intervention probabilities sum to one (exact).

**T5. Effect curves and conditional effects** (dose-response, MSMs, EP learner and conditional
contrasts, bases, effect curves, bands, heterogeneity test, targeting curves, external scores,
exposure ranking).
- A simultaneous band is labelled and computed as simultaneous (multiplier draws, `n_draws`);
  pointwise intervals are labelled pointwise.
- A constant-basis projection estimates the ATE (asymptotic: EP and TMLE are different
  estimators); the heterogeneity test's rejection rate under no heterogeneity is checked by the
  smoke with its Monte Carlo bound.
- TOC, AUTOC and Qini of a random score are near zero and of the true CATE match the oracle
  (asymptotic).
- `rank_exposures` ranks by the documented statistic, with max-T adjustment, and is invariant to
  candidate order (exact with fixed folds).

**T6. Treatment rules and regimes** (learned and optimal rule value and contrast, rule splits,
regime sets, dynamic regimes).
- The rule is learned on folds separate from those that evaluate it, as documented (exact: read
  the fold record).
- The always-treat rule's value estimates the treated counterfactual mean (asymptotic); a rule
  that never or always fires gives the documented degenerate answer or refuses.

**T7. Mediation** (interventional, natural, incremental mediation).
- Total equals direct plus indirect on the scale promised (exact where the decomposition is
  algebraic); natural effects refuse under treatment-induced confounding as documented; the
  mediator learners are the declared ones.
- A null mediator path gives an indirect effect near zero and a fully mediated law a direct
  effect near zero (asymptotic).

**T8. Longitudinal estimators** (LTMLE, SDR, IPSI over time, sequential g-computation and IPW,
parametric g-formula, SNMM and blip projections, learned regimens, separable effects, Deep
LTMLE).
- Node ordering, censoring and death handling, Markov order, and wide and long panel ingestion
  (`LongPanel`, `from_long_panel`, `to_long_panel` round trip, exact).
- With one node, the longitudinal estimate agrees with the point estimate within SE (asymptotic:
  defaults differ).
- Static, dynamic and stochastic regimes, regime contrasts and MSMs; repeated outcomes.
- The memory guard's estimate against measured peak at the reference panel.
- Deep LTMLE: the torch object is exposed at both levels (Eric, 2026-11-29); seeding and device
  handling; refusals without the torch extra.

**T9. Survival** (point and longitudinal discrete-time survival, competing risks, pooled hazards,
drift-corrected survival TMLE, survival C-TMLE, SurvivalDRTMLE, continuous-time survival and
competing risks, the Cox hazard learner, continuous-time longitudinal TMLE).
- Risk curves lie in [0, 1] and start at zero; monotonicity and cause-specific risks summing to at
  most one are checked where promised; RMST, RMTL and ratios agree with the curve (exact by
  integration of the reported curve).
- Ties, late entry where promised, administrative censoring at the horizon, no events in an arm.
- Time grids: the declared times, interpolation between event times, and tens of thousands of
  distinct event times at the reference size.

**T10. Refutations** (`refute()` and its tests, `planned_refits`, checkpoints).
- Each test's level: on a law where its assumption holds, the rejection rate in the smoke is
  within its Monte Carlo bound of the documented level.
- Power only against the alternative each test's docs say it detects, planted by a
  deliberate-mutation control: an estimator leak for the placebo, a confounder shared with the
  outcome for the negative-control outcome, anticipation or leakage for `future_treatment`, a
  misspecified pipeline for the generated-outcome tests where promised. A test is never required
  to detect an unmeasured confounder its design cannot see; where docs promise no power, power is
  reported, not judged.
- `planned_refits` equals the refits made; a stopped call resumes from `RefutationCheckpoint`
  with the same result; each test refuses on a result family it does not support.
- Per-refit cost against the fit's own cost; draw budgets are the documented defaults.

**T11. Sensitivity analyses.**
- Each bound reproduces a published worked example where one exists, computed by hand in the
  probe from the paper read first-hand.
- At a sensitivity parameter of zero, each analysis returns its own documented centre (the point
  estimate, or for marginal bounds their own weighting estimator); bounds widen monotonically in
  the parameter where promised; contour and grid agree with single calls (exact).
- `simulated_confounding`, `benchmark` and observed-covariate calibration use the declared
  covariates and refits; refits are counted.
- Positivity, truncation curve and covariate balance agree with the fit's own propensities and
  weights (exact); tested balance prints the null band and redraw p-value (decisions,
  2026-12-03).

**T12. Diagnostics and nuisance validation.** `DiagnosticsFacade` operations, `score_check`,
`correction_check`, `nuisance_diagnostics`, `learners()` (X130), inverse-weight calibration
(X132), censored PIT (X131), density checks, `assess()`, `validate()`, `run_all()`,
`CoverageStudy` and its checkpoints. Checks report a fail or nothing, never a pass (decisions,
2026-12-02); they refuse on non-TMLE fits with the redirection (decisions, 2026-11-30); `run_all`
skips refits unless asked.

**T13. Plots.** Every plot on every result family the plot-result matrix allows: it draws from
the fitted result without a silent refit, labels pointwise against simultaneous intervals and
experimental labels, sorts its x values (the CDR-006 class of defect), handles NaN and refused
cells, keeps the palette's contrast rules, returns a figure without `plt.show()` and leaves no
stray open figures, and finishes in the time of section 4 at the reference size.

**T14. Infrastructure** (learners and cross-fitting, the study API and data ingestion, results
and serialization, inference plumbing).
- The learner contract: a user-brought scikit-learn-style learner (CatBoost, LightGBM, a pipeline
  with a column transformer) works with pandas and NumPy input, categorical columns,
  `sample_weight`, `predict_proba` column order and class labels other than 0 and 1; the
  `cleverly_learner_family` marker and `nuisance_class` read as documented.
- `SuperLearner` weights, the NNLS and `nnloglik` metalearners (CDR-007 class), screeners, fold
  plans, `keep_learners`, `thread_limit`.
- Data validation: every check of C3 on the study API, with errors that name the column.
- Inference: delta method, influence covariance, bootstrap, multiplier bands, cluster, cluster
  jackknife, replicate and sparse influence, each against a hand computation.
- `save` and `load` and `VersionMismatchWarning` as the whole cross-version contract (CLAUDE.md).

## 4. Scale protocol: reference workloads and thresholds

X145 builds a shared harness in this folder (`harness/`, code only) before the scale cells of any
other row run. Rows may start C1 to C5 before it lands. The
[review procedure](../scaling-assessment-2026-11-14/review-procedure.md)'s measurement rules
apply in full; the points below add to them.

**Environment.** A cloud session: 4 cores, about 15 GB. The audit venv is `cleverly[dev]` plus
CatBoost; the `study` extra caps NumPy and pandas, so record every package version with each cell
and run the L0 cells also in a plain `dev` venv. A cell that cannot fit in the cloud runs on the
local laptop through the local RC thread only when its verdict depends on it; otherwise the row
extrapolates from the ladder and labels the figure an extrapolation. Generated data and outputs
are scratch under the 2026-12-04 rule: a `Scratch:` line in the brief or progress file, never in
`/mnt/project-files`, never committed to plans, deleted at the end of the job; only summaries and
small tables are committed.

**Learners.**
- L1, CatBoost (`iterations=500`, `depth=6`, fixed seed, `allow_writing_files=False`,
  `verbose=0`), the realistic learner of Eric's ask. It carries no family marker, so it reads
  adaptive.
- L0, an instrumented near-free learner (least squares or logistic regression on five columns)
  with the same family as L1 (no marker), to measure library overhead on the route CatBoost users
  take. A Donsker-declared variant serves only C5's label checks.
- Oracle learners (truth computed from X) for C2's exact identities.
- The default library is timed once per route at the reference size and recorded, not judged:
  its cost belongs to X138.
- The wrappers survive `sklearn.clone` and pickling, forward `predict_proba`, `classes_` and
  `sample_weight`, and satisfy the library's introspection (`supports_sample_weight`,
  `infer_task`, `accepts_groups`). X145 asserts on every route that `nuisance_class` and the
  estimates are identical wrapped and unwrapped, where the unwrapped comparator for L1 is bare
  CatBoost, and for L0 and the oracle an un-instrumented class with the same declared reading
  (the library classifies by exact class, so an instrumented wrapper reads adaptive unless it
  declares a family). The instrumentation forwards `cleverly_learner_family` when the wrapped
  class declares one. Each fit and predict call appends its wall time and rows to a per-process
  log.

**Measurement.**
- Each cell runs in a fresh, bounded subprocess with stage markers (import, data, fit, report,
  plot). Peak memory is the whole-process high-water RSS including children, plus `/dev/shm`
  use; `tracemalloc` is never used for timing or totals (it misses CatBoost's native memory).
- Cold (first call: imports, thread-pool controllers, lazy imports) and warm runs are separated;
  verdict figures are warm medians of at least 3 repeats with their dispersion. Profiling runs
  are separate from timed runs.
- Threads: verdict cells run with `n_jobs=1`, the BLAS and OpenMP variables fixed as in
  `guide/studies.md`, and CatBoost `thread_count=4`; each route records both the library default
  and `thread_limit(4)`, and one cell runs `n_jobs=4` with CatBoost `thread_count=1` to expose
  oversubscription.
- Hidden overhead: rows predicted and fits made are counted against the minimum the method needs
  and against `planned_fits`; redundant calls count as overhead, not learner time.

**Data.** A synthetic generator with a known truth: p covariates (70% continuous and correlated,
20% binary, 10% categorical with 5 to 50 levels; a stress variant adds a 1,000-level category),
binary, multi-arm or continuous treatment, binary, continuous or bounded outcome, moderate
overlap (propensities in [0.05, 0.95]) and a weak-overlap variant. Longitudinal: 5 nodes,
100 baseline covariates plus 10 time-varying per node. Discrete survival: 20 intervals.
Continuous time: nearly all-distinct event times. Mediation: one binary and one five-column
mediator. Clustered: 2,000 clusters. Rows add route-specific dimensions (regimens, bins, causes,
draws) from the review procedure's stress table.

**Cells.**
- R0: n = 100,000, p = 100, L0. R1: the same with L1. These are the verdict cells.
- n ladder: 10k, 30k, 100k, 300k at p = 100, L0. p ladder: 20, 100, 300 at n = 100k, L0.
- R2: n = 100k, p = 300, L1, for routes whose cost grows with p.
- Every cell records completed, refused, timed out, memory-guarded or not attempted.

**Usability of defaults.** Every route's default configuration gets an end-to-end R1 wall-time
class: usable (under 1 h on 4 cores), slow (1 to 4 h) or unusable (over 4 h). Memory is judged by
the thresholds below only; a default that runs out of memory stays a blocker. An unusable default
is a major finding (class `time`) unless the library states its cost before
running (from `planned_fits`) and names a cheaper option; with such a statement it is reported to
Eric as information. Configurations a user chooses outside the defaults are judged by the
thresholds below, not by this class. Intrinsic cost is otherwise not a finding: an analysis
whose design multiplies refits (a bootstrap, a greedy C-TMLE search) is judged on whether its
count is reported before it runs and whether each refit costs what a fit does. Fewer folds, bins,
draws or candidates are user choices, not fixes.

**Thresholds** (fixed before any run; a later plan review may amend them, a row may not):

| measure | major | blocker |
| --- | --- | --- |
| library overhead of one estimator fit (R0 overhead, wall minus learner time) | > max(2 min, 0.5 x the same route's R1 learner time) | > max(30 min, 5 x that learner time) |
| peak memory above the input on any ladder fit | > 8 copies of the largest design (X, the widest history design or the pooled stack); or > 3 GB at R0/R1; or a ladder extrapolation > 8 GB at n = 1M, p = 100 | out of memory or > 12 GB at R0 or R1 |
| growth of library code with n, where the algorithm is linear | fitted exponent > 1.3 | |
| growth of library code with p (learner excluded) | fitted exponent > 1.5 | |
| a diagnostic or sensitivity analysis with no refit (Eric's exceptions: plug-in nu² bounds use 1.0 x the fit; the learner history check may take 3 to 4 x when it prints its bound first and names how to skip it) | > max(60 s, 0.5 x the fit's wall time) | > 30 min |
| an analysis with refits | per-refit cost > 1.3 x the fit's cost, or refits differ from `planned_refits` | |
| a plot from a fitted result | > 30 s or > 1 GB, or a silent refit | > 10 min |
| guards | a guard that lets a fit die, or refuses a fit that completes in 15 GB with an explicit `max_memory_bytes` | |

Amendment (X137 plan review 2, 2026-12-07, `rows/X137/plan-survival-memory-review-2.md`): for a
fit with `hazard_pooling="pooled"`, the 1M extrapolation line is 8 GB plus M_train, where
M_train is 8 bytes x (w + 1) x the at-risk stacked rows of the largest training fold (all of
them on one fold), counted once per process that fits at the same time. M_train is measured on
the pooled n ladder. Every other stack-sized array, including a single-fold fit's whole
prediction stack, counts against the 8 GB. The 3 GB line at R0 and R1 and the 8-copy rule are
unchanged.

Amendment (Eric, 2026-12-09, decision cards in X137's thread; `rows/X137/plan-f5-residuals.md`,
`plan-f5-walk.md`): for a node-wise survival fit (X168-F5), the 8-copy rule counts 8 designs plus
the per-node records the result itself returns (n x T arrays it must keep); for a node-wise
hazard fit, also plus 4 arrays of n x T x L x J (the walk's floor: current and trial hazards,
mechanism, events). Working copies above those are still cut and judged. The 3 GB line at R0 and
R1 and the 8 GB line at 1M x 100 are unchanged.

Amendment (Eric, 2026-12-17, decision cards in X142's thread; `rows/X142/plan-9z.md` section 4):
for the dose-response curve and the continuous-dose MSM (X158-F9), each line (8 designs, 3 GB at
R0 and R1, 8 GB at 1M x 100) counts, on top, the treatment density's largest training table
(`8 x R x (c + h)` bytes plus `8 x R x 4` for its vectors, `R` the largest fold's record count,
once per fold fitted at the same time) and the fit's node predictions (`8 n K` per copy: the
curve one, the MSM two). At R1 the treatment learner's own copy of that table (CatBoost keeps
about 0.8 x its bytes resident, `rows/X142/9z-ladder/catboost-probe/`) counts as learner memory.
Every other copy is still cut and judged.

## 5. How an audit row runs

- **Models.** The audit thread runs on the review model and effort of the project instructions:
  an audit is a review. Measurement cells over an hour go to a run-only runner under a brief, on
  the runner model, as studies do; shorter cells run in the audit thread.
- **Start.** Read `README.md`, the row's `row.md`, its roster entry, sections 1 to 7 here, the
  X136 to X143 scopes the roster names, the area reports and clean passes of the
  [2026-12-03 scaling review](../scaling-review-2026-12-03/README.md), the
  [2026-11-14 scaling assessment](../scaling-assessment-2026-11-14.md) (its ladders at p = 4 and
  inventories), the [findings index](findings/README.md) and the triage of the earlier external reviews
  (`codex-deep-review-triage.md`), so known findings and cleared paths are not redone.
- **Steps.** (1) `rows/<ID>/promises.md` (C1). (2) Probes in `rows/<ID>/probes/`: small scripts
  on synthetic data, run in the cloud against a pinned cleverly-tmle `main` commit. (3) Findings,
  one file each (section 6). (4) `rows/<ID>/coverage.md`, a verdict for every checklist item.
  (5) A findings review: a fresh subagent on the review model reruns each blocker and major
  repro, tries to refute it, dedupes against the index and reads the coverage file for skipped
  items; remediation and repeat reviews follow the review loop. (6) A summary to the coordinator
  for Eric.
- **No code during the audit.** The audit makes no library change. A confirmed blocker is sent
  to the coordinator the moment it is confirmed, so its fix can start in parallel (section 6).
- **Rules.** Never the full test suite in the cloud: targeted tests only, and CI runs the rest.
  Push after each step through plans PRs and keep `progress.md`'s "Current state" current, so a
  fresh thread can resume. Read papers first-hand: a blocked paper goes to the local research
  thread through the coordinator.
- **Open rows.** X94 (Deep LTMLE), X5 (mediation), X2, X54, X6, X131 and X132 have open threads
  or branches. The audit reads `main` only. A finding in code that an open row's branch changes
  is filed with a dependency on that row and sent to its thread. If that row stays paused more
  than 3 days, the fix goes to `main` through the fix flow and the paused branch merges `main`
  when it resumes.
- **Done.** The audit phase ends when every checklist item has a verdict, the findings review is
  clean, and every blocker and major has a fix-table entry with an owner. The row then stays open
  with status "fixing" until every one of its `<ID>-F<n>` entries and its minors PR have merged
  or been handed to a named owner (a scaling row, an F item, a declared study), and closes after
  that like any other row. A fix thread keeps its handoff in `rows/<ID>/fixes/F<n>/progress.md`,
  not in `handoffs/`.

## 6. Filing and fixing findings

**One file per finding**, in this folder's [findings/](findings/README.md) directory:
`findings/<ID>-F<n>.md` with severity, class, the root-cause `file:line` at the pinned commit,
the promise broken (with link), observed behavior, a minimal repro command, the pinned commit and
its disposition. A row greps `findings/` by root cause before filing; a duplicate adds an "also
seen in <ID>" line to the existing file, which only that line touches, so parallel PRs do not
collide.

**Dispositions.**

| finding | goes to |
| --- | --- |
| a confirmed blocker or major | a `fix:` line in `rows/<ID>/row.md` ("Fixes first" in TRACKER.md), id `<ID>-F<n>` (a finding of an audit row, not an F investigation), ranked by the table's rules; owned by a fix thread, by default the audit thread once its audit phase ends, earlier when the coordinator starts one for a blocker. Its plan, reviews and progress live in `rows/<ID>/fixes/F<n>/` of the still-open audit row. Each fix follows the normal path: a short plan and plan review when not mechanical, implementation review, targeted tests with a regression test or deliberate-mutation witness, the docs-impact step, a study regenerated when the fix moves its result, admin merge on green CI. The PR body states `study moved: none` or `study moved: <study> regenerated in #N`; the release gate reads it ([archived release plan](https://github.com/esbraun/cleverly-beta-plans/blob/1fe29fbf0391b7fa0ad816261fea7d0d4d4c7b5b/rows/RELEASE-0.2.11/plan.md#1-the-gate) G5) |
| minors and nits | batched into one cleverly-tmle PR per audit row after its majors, same path |
| a chokepoint inside an X136 to X143 scope | that scaling row's evidence file (section 7) |
| a new chokepoint outside those scopes | a fix-table entry like any major; a fix that is not exact and small becomes a scaling row under the review procedure, opened through the coordinator |
| a fix that needs new theory | an F item; the composition refuses meanwhile, and the refusal is the fix |
| a promise that is wrong where the code is right | a docs fix in the batch PR |
| an alarm seen only in a smoke | a declared study under `guide/studies.md` (design review, runner, reading) before any verdict moves |

The red-cell rule holds: no threshold, floor, margin, law or cell changes to make a check pass.

**Hot files.** A few large files will collect fixes from many rows. Fixes in them go through the
owning row's fix thread, which batches them, and a later PR builds on an earlier one's branch
when they touch the same lines (project PR rule).

| file (under `src/cleverly/`) | owner |
| --- | --- |
| `study.py`, `methods.py`, `_planned_fits.py` | X147 |
| `_summary/`, `provenance.py`, `estimators/serialize.py` | X148 |
| `estimators/_nuisance.py`, `estimators/tmle.py` | X150 |
| `assessment.py` | X178 |
| `_support_rows.py`, `_inference_status.py`, `_support.py` | X182 |

Every other module's owner is its row in [symbol-map.md](symbol-map.md). When the owner has no
active fix thread yet, the finding's own fix thread makes the change, and the owner's later fixes
build on that branch. When several fixes move
one registered study, the coordinator sequences them so the study regenerates once, after the
last.

## 7. The scaling rows X136 to X143

The 2026-12-03 review scoped seven unowned priority rows at 1M x 500 (X136, X137, X138, X140,
X141, X142, X143; X139 closed). The audit builds on them rather than duplicating them.

- The audit rows measure those rows' chokepoints at Eric's 100k x 100 reference and on the ladder,
  and write the result into the scaling row's `rows/X13x/audit-evidence-<ID>.md` (its own file,
  so parallel PRs do not collide): reproduced, not reproduced at this size, or worse than scoped.
  A chokepoint that breaches a section 4 threshold at 100k x 100 is also an audit finding with a
  fix-table entry pointing at the scaling row.
- A scaling row may be claimed per chokepoint as soon as the audit row covering that chokepoint
  has filed its evidence, or at once using the X145 harness; it does not wait for later waves.
  Its own step 1, confirming the 1M x 500 diagnoses, stays, as do its 1M x 500 targets.
- The scaling rows rank below the audit rows and the fix table, and above the feature rows.

Generated from the roster's "feeds" column:

| scaling row | fed by audit rows |
| --- | --- |
| X136 point copies, preflight, saved size | X147, X148, X150, X151, X152, X160, X161, X162, X164 |
| X137 longitudinal history designs, pooled stacks | X157, X163, X164, X165, X166, X167, X168 |
| X138 built-in learner kernels, default-stack cost | X146 |
| X140 collaborative searches | X153, X169 |
| X141 wide dictionaries | X154, X155, X159, X165 |
| X142 continuous-treatment densities | X156, X158, X166, X179 |
| X143 sensitivity, balance, refutation | X172, X173, X174, X175, X176, X177, X178, X179, X181 |

## 8. IDs, waves and TRACKER placement

The rows take **X145 to X183** (39 rows, row order 126 to 164); the IDs line moves to X184 and
row order 165. Like X136 to X143, they are X rows without `docs/roadmap.md` sections: an audit
delivers fixes, not a feature. They sit in a new priority section, "Adversarial audit (Eric,
2026-12-06, first priority)", at the top of TRACKER's Priority. Their confirmed blockers and
majors join the fix table (section 6); "Scaling at wide p" follows section 7.

The waves are in the [roster](roster.md#waves). Wave 0 (X145) builds the harness, fuzzer and
support cross-check; X182 (the label cross-check) is in wave 1 because every row's C5 starts from
it.

In-flight paused rows (X94 S-d registration, X54 S-l2 and S-l3 redesign, X132 Part C, X131 B and
C) and the queued X133 and X144 are Eric's call: by default they keep their threads but take no
new compute until wave 1 is staffed.

Rows join TRACKER's open rows, with `rows/<ID>/scope.md` generated from the roster, in a second
plans PR after Eric approves the roster. That PR also updates the X136 to X143 next steps and the
"Scaling at wide p" text to section 7. This PR reserves the IDs and adds the priority section
marked as awaiting approval.
