External follow-up audit of `cleverly`: user seams, statistical validity, and scale

You are an independent auditor. You did not write this library. Your job is to find out whether an
external data scientist can rely on `cleverly` (repository `esbraun/cleverly-tmle`) for
high-stakes work: a clinical, policy, or business decision where a wrong or overconfident answer
costs something real. Look at three things across all functionality and all documentation:

1. **Seams the end user experiences.** These are the places where one part of the library hands off
   to another, or where the docs hand off to the code. A user moves through them in a single
   analysis without knowing that module boundaries exist.
2. **Statistical validity.** Wherever the library labels an answer `supported`, its point estimate
   and interval must earn that label in the settings a real analyst will hit. Where it does not
   earn it, the label, a refusal, or a warning must say so.
3. **Scale appropriate to each method.** Each method should handle the data sizes (rows and
   features) that its algorithm naturally allows. When a method cannot, the library has to say so
   before it runs, not after hours of work or an out-of-memory crash.

You fix nothing. You write one findings file (section 11) that a maintainer who never saw your
session can triage. The project's own agents will confirm and fix what you find. This prompt is
self-contained, and the files it points to are public.

This audit runs on Codex cloud and fans out across many parallel tasks. Section 2 gives the roles,
the fan-out procedure, and the testing rules. Read all of this prompt before you start any task.

## 1. Ground rules

- **Read-only on the library.** Do not edit, commit, push, or open issues or pull requests in
  `esbraun/cleverly-tmle`. You write only into `esbraun/cleverly-beta-plans`, under
  `external-review/external-follow-up-audit/` and the final findings file (sections 2 and 11).
- **Pin one commit.** Audit one commit of `cleverly-tmle` `main`. Record its full SHA in your
  header. Every `file:line` you cite refers to that commit.
- **Probes are expected.** Write and run scripts that import `cleverly` to confirm a suspicion.
  Keep them in `external-review/external-follow-up-audit/probes/<workstream>/` (section 2.4).
  Seed every probe. Paste each probe your finding relies on into the finding (trimmed to the minimum).
- **Do not run the full test suite or regenerate registered studies.** Each takes hours. Targeted
  tests are fine (`pytest -q tests/unit/test_x.py -k name`).
- **Resource limits.** Record your machine (cores, RAM, OS, Python and package versions) in the
  header. Keep each probe within about 60 minutes and within your machine's memory less 2 GB. When
  a cell would not fit, run a ladder of smaller sizes and extrapolate with a fitted exponent. Label
  every extrapolated number as an extrapolation, and give the sizes it came from.
- **Simulation honesty.** For every Monte Carlo check, state the replicate count, the Monte Carlo
  standard error of the quantity you judge, and your alarm rule, all *before* you look at the
  result. A miss inside Monte Carlo error is not a finding. If a coverage alarm is near the line,
  rerun it once with a fresh seed and four times the replicates, and report both runs.
- **Report plainly.** Say what is wrong and how sure you are. A well-argued but unconfirmed
  suspicion is useful if you label it `suspected` and say what would settle it.
- **No compatibility findings.** The project keeps no backward compatibility for the API or saved
  artifacts, so do not report a break between versions.

## 2. Running on Codex cloud: roles, fan-out, and testing

### 2.1 Roles and models

| role | model | does |
| --- | --- | --- |
| **Lead** | Astra 6.3, high effort | Pins the commit. Opens the workstream tasks (section 8) with their briefs. Writes the study briefs for Sol. Runs the findings review. Merges the workstream files into the final findings file. |
| **Workstream auditor** | Astra 6.3, high effort | Owns one workstream. Reads code and docs, writes and runs probes and short checks, designs any simulation or scale ladder, and interprets every result. Writes its workstream file. |
| **Study runner** | Sol 6.2 | Runs one long simulation or scale ladder exactly as an auditor's brief specifies. Changes no design, seed, cell, threshold, or law, and never reruns a cell to change its result. Reports raw outputs and summaries back. Makes no judgement about whether a result is a finding. |
| **Finding reviewer** | Astra 6.3, high effort | A fresh task that has not seen the auditor's reasoning. It reruns each S1 and S2 repro, tries to refute it, and checks it against the earlier findings and the known limits (section 4). |

Only Astra 6.3 designs studies, judges results, and assigns severity. Sol 6.2 only runs studies.

### 2.2 Environment

Create one Codex cloud environment on the repository `esbraun/cleverly-beta-plans`, because that
is where the output goes. Give it this setup script. The setup phase has internet access. Also
enable agent internet access (limited to `github.com`, `pypi.org`, and
`files.pythonhosted.org` is enough), because workstream A installs the PyPI wheel during the
task.

```bash
git clone https://github.com/esbraun/cleverly-tmle.git /workspace/cleverly-tmle
cd /workspace/cleverly-tmle
git checkout e42b72ba6b8aea7dde178f4c02ab8eb85654a62e               # the lead fills this in before opening any task
pip install uv
uv venv --python 3.13 .venv && uv pip install -p .venv -e ".[dev,docs]"
uv pip install -p .venv catboost lightgbm pyarrow polars
uv venv --python 3.13 /workspace/wheel-venv && uv pip install -p /workspace/wheel-venv "cleverly[all]"
.venv/bin/python -c "import cleverly; print(cleverly.__version__)"
```

`export` in the setup script does not carry into the task, so call `.venv/bin/python` by its
path. R is not needed, because comparator runs are committed as artifacts. A user installs from
PyPI, not from an editable checkout, so differences between `/workspace/wheel-venv` and the
pinned checkout count as seams.

Each task should record its container's cores and RAM (`nproc`, `free -g`) in its workstream
file. Size scale ladders to that container, and extrapolate beyond it with a labelled fit.

### 2.3 Fan-out procedure

1. **Lead, task 0.** Pin the commit: the head of `cleverly-tmle` `main` when you start. Put it in
   the setup script. Commit this prompt to `cleverly-beta-plans` as
   `external-review/external-follow-up-audit.md`, with the SHA filled in, on the branch
   `external/follow-up-audit-<YYYY-MM-DD>`. Every later task reads it from there.
2. **Workstream tasks.** Open one Astra 6.3 high task per workstream in section 8, all in
   parallel, on that branch. Use this prompt: "Read
   `external-review/external-follow-up-audit.md` on branch `external/follow-up-audit-<date>`.
   You are workstream `<id>`. Do only that workstream, following sections 1 to 11." Give the
   journeys B1 to B6 one task each, and H1 and H2 one task each. If your tasks support
   sub-agents, an auditor may fan out further inside its scope, for example one sub-agent per
   result family or per support row. Each sub-agent gets the same rules and writes into its
   parent's workstream file.
3. **Study tasks.** When an auditor needs a run longer than about 20 minutes (a coverage
   simulation or a scale ladder), it first runs a pilot of a few replicates or the smallest cell
   itself, to check that the run works and to time it. Then it writes a brief to
   `external-review/external-follow-up-audit/briefs/<ws>-<n>.md`. The brief gives the pinned
   SHA, the exact script (committed next to the brief), the cells, the replicates and seeds, the
   pre-registered alarm rule and Monte Carlo SE, the expected wall time, the checkpoint
   interval, and where the outputs go. The lead opens a Sol 6.2 task on that brief. The runner
   writes raw results to
   `external-review/external-follow-up-audit/runs/<ws>-<n>/` in chunks, with each chunk
   committed as it completes, so a cut-off task can resume from the last chunk. Keep committed
   outputs small (summaries and CSVs, not raw data frames). Large generated data stays in the
   container. The auditor reads the outputs and judges them. If a run's design needs changing,
   that is a new brief, not an edit to the old one.
4. **Findings review.** When a workstream file is done, the lead opens an Astra 6.3 high
   reviewer task on it (section 2.1). Each S1 or S2 finding the reviewer cannot reproduce or
   successfully refutes goes back to the auditor. The auditor either fixes it or downgrades it,
   and records why. Repeat until the review finds nothing to change.
5. **Merge.** The lead dedupes across workstreams (by root-cause `file:line`) and numbers the
   findings. It writes the final file (section 11) and the scorecard, then opens the pull
   request.

Each task commits its own files only, under its own workstream path, so parallel tasks never edit
the same file. Commit after each meaningful step. A task can stop without warning, and an
uncommitted probe is lost.

### 2.4 Testing rules

- **Never run the full test suite or regenerate a registered study.** On a cloud container each
  takes many hours. Run targeted tests only: `.venv/bin/pytest -q tests/unit/<module>.py -k
  <name>`. A notebook check is `.venv/bin/pytest -q tests/unit/test_documentation_runtime.py -k
  <stem> -m slow`.
- **Probes are scripts, not tests.** Put them in
  `external-review/external-follow-up-audit/probes/<ws>/`. Each is a standalone, seeded script
  that runs against `/workspace/cleverly-tmle` and prints the observed result next to the
  expected one. Do not add files to `cleverly-tmle`.
- **Pre-register simulation checks.** Before any Monte Carlo run, write the law, the truth and
  how it was computed independently, the learners, n, replicates, seeds, the quantity judged, its
  Monte Carlo SE, and the alarm rule. A result is read against that, never against a line
  chosen afterwards.
- **Use controls.** Every check you rely on to clear a method needs a deliberate-mutation or
  planted-alternative control that shows the check can fail. For example, flip a sign in a
  monkeypatched copy of the estimator, or plant the confounder a test claims to detect. A check
  whose control passes proves nothing, so report it as inconclusive.
- **Timing cells run in a fresh subprocess**, with BLAS and OpenMP threads fixed
  (`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`) and recorded. Measure peak RSS
  including children (for example `/usr/bin/time -v` or `psutil` polling), not `tracemalloc`,
  which misses native memory.
- **Pilot before long runs.** A run that would take over 20 minutes needs a pilot first. A run
  likely to fail, or to finish inconclusive, should be redesigned before it is handed to Sol.

## 3. What the library is, and what it promises

`cleverly` is a Python package for causal inference built around targeted minimum loss-based
estimation (TMLE) and the related efficient plug-in (EP) learner. A user wraps a data frame in a
`CausalStudy` with a design (`PointTreatment`, longitudinal and time-to-event designs), calls
`identify()` with an estimand (`ATE`, risk ratio, a policy, a curve, and so on), and calls
`estimate()`. The library fits nuisance models with learners that the user brings, or with a
default Super Learner. It targets the fit, then reports estimates with influence-curve-based
inference. Results then feed diagnostics (`result.diagnostics`), sensitivity analyses,
`refute()`, plots, `summary()`, `to_frame()`, and `save()`/`load()`. The library covers
point-treatment effects, missing outcomes, sampling designs (weights, clusters, two-phase,
case-control, replicate weights), mediation, conditional effects, dose-response and MSMs,
stochastic, shift, and incremental interventions, learned treatment rules, longitudinal
treatments, and discrete- and continuous-time survival with competing risks.

These design commitments decide what counts as a defect:

1. **TMLE first.** Non-TMLE estimators (IPW, g-computation, the parametric g-formula, adaptive
   IPTW) exist only as auxiliary tools, and they should say so and point to the TMLE route.
2. **Refuse rather than approximate.** A well-posed request that the library cannot answer
   correctly must raise an explicit refusal before any expensive work. The refusal names what is
   missing. A silent approximation to a different estimand is a defect. An explicit refusal is
   not.
3. **Support labels.** Every estimate carries a label. `supported` means that registered
   validation evidence (an exact-law check plus a registered Monte Carlo study) covers *this*
   configuration: its estimand, intervention, outcome type, learner class, sample size, cluster
   count and imbalance, overlap, and option values. `experimental` means no such evidence exists.
   Some intervals are withheld with a stated reason. A `supported` label on a configuration that
   its evidence did not measure is a defect, even when the number happens to be right. The labels
   are computed from `src/cleverly/_support_rows.py`, `_support.py`, and `_inference_status.py`.
4. **The user brings the learner.** The library does not certify nuisance learners, and which
   learner a user picks is not a finding. The library's *handling* of any scikit-learn-compatible
   learner is in scope: CatBoost, LightGBM, pipelines, categorical columns, `sample_weight`,
   class labels other than 0/1, and `n_jobs` and thread control. An adaptive learner with no
   declared function-class marker is fit out of fold and reads adaptive. Below 40 clusters,
   every adaptive fit reads `experimental`.
5. **Cost is stated before it is spent.** `study.planned_fits(...)` and
   `result.planned_refits(...)` report the learner fits a call will make. Memory limits
   (`max_memory_bytes`) change how a fit runs, never what it returns. A default that is
   inherently slow is acceptable if the library states its cost before running and names a
   cheaper option. Silently running for hours, or running out of memory, is not acceptable. The
   user chooses `n_jobs` and the CPUs for each nuisance. Never assume a parallel configuration.
6. **Diagnostics report a failure or nothing.** Checks never print a "pass".
7. **Every shipped method has recorded evidence.** It has exact-law instruments (Gateaux
   derivatives, remainder identities, deliberate-mutation controls) and registered Monte Carlo
   studies (`tests/canonical/<study>/`, about 320) whose verdicts the fast test suite recomputes.

## 4. What has already been audited (read this first; do not redo it)

Three reviews came before this one. All of them are in `cleverly-beta-plans/external-review/`.

- **An external deep review** (`codex-deep-review*.md`, November 2026) produced 8 findings and 2
  questions. All were confirmed and fixed. Its triage file shows the format the project expects.
- **Two scaling reviews.** `scaling-assessment-2026-11-14.md` covered n up to 1M at p = 4, and
  `scaling-review-2026-12-03/` covered wide p, extrapolated to 1M x 500. Its README lists the
  "clean passes".
- **An adversarial library audit** (`library-audit-2026-12-06/`, 39 internal rows X145 to X183).
  Read its `README.md` (the plan: checklists C1 to C7, T1 to T14, scale thresholds),
  `roster.md`, and the 291 finding files in `findings/`. It reported 33 blockers, 82 majors,
  161 minors, and 13 nits. Nearly all are now fixed on `main` (about 860 commits since
  2026-12-06). Two patterns dominated the blockers:
  - **Support labels wider than their evidence** (about 25 of 33). A row read `supported` at any
    odds factor, delta, kernel, Gamma, truncation level, outcome type, schedule, or cluster
    structure, though its study measured only part of that range. Examples: X157-F3, X158-F8,
    X159-F1, X176-F1, X182-F5, X151-F1.
  - **Defaults that run out of memory at 100,000 rows x 100 features** with no guard or cost
    statement. Examples: X153-F1 (C-TMLE cache), X154-F1, X160-F2, X166-F1, X167-F1, X173-F5,
    X175-F2.
  - It also found a few genuinely wrong numbers that read `supported`: X152-F2 (a CDE on a
    non-0/1 intermediate), X152-F4, X161-F5 (a learned-rule replay on reordered rows), X164-F3
    (a BCa bootstrap ignoring `step_bound`), and X159-F4 (a modifier-name collision).

That audit was organized **by symbol**: each row owned a set of modules. It did not walk an
analysis end to end, did not systematically cross features owned by different rows, and judged
scale against one reference size (100k x 100) instead of each method's natural envelope. Your
audit fills those gaps. Re-reporting a finding that is already in `findings/` is wasted work,
unless it has regressed on your commit or its fix is incomplete. In those cases, cite the old id.

**Known limits.** Before you report a limit, check whether the project already documents it. Look
in `docs/technical-reference/scope-and-refusals.md`, `hard-stop-review.md`,
`natural-extension-verdicts.md`, `evidence.md` ("What this table says is missing"), the method's
page under `docs/technical-reference/method-evidence/`, and `docs/user-guide/run-time-and-memory.md`.
Report a known limit only when the docs understate it, a user would not find it at the point of
use, or the code does not do what the page says. **Still in progress:** sampling-design row X151.
Its F5 and F18 findings cover under-coverage when an arm's inverse-propensity weight sits on a
few dozen rows, and a calibrated-SE fix is being built. Report new evidence on that problem, but
do not report the problem itself as new.

## 5. Lens A: seams the end user experiences

The user sees one analysis, not modules. A seam defect is any point where an analysis that follows
the docs gives an inconsistent, misleading, or broken result while each part looks fine alone.
Hunt for these classes:

- **Docs to code.** Every runnable example in `README.md`, `docs/user-guide/`,
  `docs/getting-started/`, `docs/technical-reference/`, and the notebooks in `docs/examples/`
  should run on the pinned commit *and on the PyPI wheel*, and print what the page says it
  prints. Parameter names, defaults, and return types on a page match the signature. A page that
  steers a user toward an option that then refuses, or that the evidence does not cover, is a
  seam defect. `docs/user-guide/capabilities.md` should agree with `available_methods()`,
  `capabilities`, and the refusals.
- **Estimate to downstream tool.** Each result family (point, curve, longitudinal, survival,
  mediation, rule, MSM, and so on) should work with every diagnostic, sensitivity analysis,
  `refute()` test, plot, `summary()`, `to_frame()`, `contrast()`, `covariance()`, and
  `save()`/`load()` that the docs say it supports. Each one should refuse cleanly where the
  docs say it does not. Check that the label, estimand, n, interval type (pointwise or
  simultaneous), and warnings carry through unchanged. That covers derived and transformed
  estimates, results after `load()`, and the figure's annotations. A sensitivity bound or
  refutation must analyse the *same* estimand and nuisances as the fit it is attached to.
- **Option to option.** Real analyses combine options that different parts of the code
  implement. Cross them deliberately, in pairs and triples: sampling weights x clusters x
  missing outcomes x CV-TMLE or repeated splits x a user learner x categorical covariates x a
  binary, bounded, or continuous outcome x multi-arm treatment x ATT/ATC x a ratio estimand x
  a policy or shift x survival or longitudinal designs x `max_memory_bytes` x `n_jobs`. Each
  combination must either compute the right estimand with an honest label, or refuse by name.
  Use the composition lists in `available_methods()` and the support rows to choose the cells
  most likely to break. Choose the combinations a real analyst would use, not random ones.
- **Data to design.** Messy real data at ingestion: pandas with a non-default index, polars,
  Arrow-backed pandas, `pyarrow.Table`, nullable `Int64`/`boolean`, string, boolean, and
  categorical treatments, high-cardinality categoricals, missing values in each role, dotted or
  non-string column names, duplicated or collinear columns, unsorted panels, and ids repeated
  across clusters. Errors must be `CleverlyError` types that name the user's column. The user's
  frame must never be mutated.
- **What the user reads.** `summary()` text, `repr`, warnings, refusal messages, and figure
  labels are the interface a non-specialist trusts. A sentence that overstates certainty, omits
  a condition the estimate rests on, names the wrong cause or option, or fires warnings so often
  that users will ignore them is a seam defect. A warning that should fire and does not is one
  too.
- **Reproducibility.** The same `random_state` gives the same numbers on repeated runs. Changing
  `n_jobs`, `keep_learners`, or `max_memory_bytes` changes no reported number. Row order and
  column order do not matter, where they should not (use explicit folds keyed to unit ids). No
  global state changes: NumPy's global RNG, warning filters, matplotlib rcParams, open figures,
  and thread pools.

## 6. Lens B: statistical validity

Where the library says `supported`, check that a high-stakes user can believe it. Work at the
settings real analysts hit, not only the friendly ones the studies chose.

- **Label scope, done systematically.** This was the largest blocker class last time, so do it
  exhaustively. Do not sample it. For every support row in `src/cleverly/_support_rows.py`,
  list the dimensions on which its `supported` label is conditioned (the code), and the grid its
  licensing study actually measured (the study's declaration and committed `properties.csv` or
  equivalent under `tests/canonical/<study>/`). Report every dimension a user can vary that
  changes the estimator's behavior and that the row neither measures nor conditions on. Such
  dimensions include outcome type, treatment arity, the range of the intervention parameter, n
  below the smallest measured cell, overlap, cluster count and imbalance, categorical
  cardinality, number of covariates relative to n, learner class, fold count, and every option
  default a user can change. Probe a sample of them to show the label still reads `supported`.
  Include a table of every row checked, so the project can see the coverage.
- **Stress settings.** Run independent coverage and bias checks on supported routes under the
  conditions where TMLE inference is known to be fragile. These include weak overlap
  (propensities near the truncation bound), rare binary outcomes (1 to 5% events), small
  effective sample size in one arm, many covariates relative to n (p/n from 0.05 to 0.5),
  heavy-tailed continuous outcomes, high-cardinality categoricals, few clusters with unequal
  sizes, and strong effect heterogeneity. Use laws with a known truth (the committed laws in
  `tests/studies/_*_law.py` or your own, with the truth computed independently), learners that
  converge on that law, and enough replicates that the Monte Carlo error is small next to the
  gap you are testing. For 95% coverage, use at least 500 replicates (SE about 0.01). Compare
  against the label. Undercoverage that reads `supported` is S1. The same undercoverage reading
  `experimental` with a warning is not a defect, but list it in the scorecard (section 11).
- **Estimator correctness on code that changed recently.** Many fixes since 2026-12-06 added new
  estimator code: memory-chunked paths, calibrated standard errors, refusals, cost guards, and
  new support rows. For core routes, check that the targeted fit solves its efficient-score
  equation to the promised tolerance. Check the clever covariate and influence curve against
  the EIF of the target (cite the source paper, section, and equation). Check that a chunked or
  memory-limited path returns the same numbers as the unconstrained path. Check that
  cross-fitting never evaluates a row with a nuisance that saw it. Exact-law checks are blind
  to terms that vanish at the truth, so for each sign, mask, or guard you verify, use a law
  where that term is nonzero.
- **The evidence chain.** For a sample of at least eight registered studies across different
  families, check that the truth is computed for the same estimand the estimator targets, that
  each deliberate-mutation control can actually fail, and that the verdict rules
  (`docs/technical-reference/method-evidence/how-to-read.md`) cannot pass a cell whose tolerance
  is wide next to the effect it should detect. Weight your sample toward studies that license
  high-traffic routes (point ATE and risk ratio with clusters or weights, survival curves, LTMLE
  regime contrasts).
- **Sensitivity and refutation honesty.** In high-stakes use, these tools decide whether a
  result is believed. Each sensitivity bound should reproduce a published worked example from
  its primary source (read the paper first-hand). It should return its documented center at a
  parameter value of zero, and it should be monotone where promised. Each refutation test
  should hold its level under its null and have power against the alternative its docs claim
  (plant it). It must not imply protection it cannot give, for example implying that a placebo
  test detects unmeasured confounding.
- **Auxiliary estimators.** The non-TMLE tools must not present themselves as equivalent
  alternatives with equally licensed inference.

## 7. Lens C: scale appropriate to each method

Methods have different natural envelopes. A point TMLE is learner-bound and roughly linear in n.
A greedy C-TMLE search multiplies fits by its candidate count. Continuous-time survival grows
with n times the number of distinct event times. Longitudinal TMLE grows with nodes times history
width. A Riesz dictionary grows like J^d. A refutation multiplies the fit by its draws. The
question is not whether every method handles 1M x 1,000. The question is whether each one reaches
the envelope its algorithm allows, and whether the library tells the user that envelope honestly
and in time.

- **Build a scale-envelope table.** For every estimator family, and for each diagnostic,
  sensitivity analysis, refutation, and plot that runs on a fitted result, record its natural
  complexity in n, p, and the method's own dimensions (nodes, times, candidates, bins, draws).
  Derive the complexity from the algorithm and its source paper, not from the code. Then measure
  the library. Ladders: n in {10k, 30k, 100k, 300k, 1M} at p = 100, and p in
  {20, 100, 300, 1,000} at n = 100k, as far as your machine allows. Use two learner settings:
  (L0) a near-free learner (logistic or least squares on five columns) to isolate *library
  overhead*, and (L1) CatBoost (`iterations=500, depth=6, thread_count=<cores>,
  allow_writing_files=False, verbose=0`) as the realistic scalable learner. Record wall time
  split into learner time and library overhead, peak RSS including children, copies of the
  largest design held at peak, fitted n- and p-exponents of the library overhead, and whether
  the call completed, refused, was guarded, timed out, or crashed. Run each timing cell in a
  fresh subprocess. Separate cold from warm runs, and report the warm median of at least 3
  repeats.
- **Judge against the method's envelope.** Report a finding when the library overhead grows
  faster than the algorithm requires (for example, an n^2 step in a method that is linear in
  n). Report one when the library holds more than about 8 copies of the largest design without
  documenting why, when it runs out of memory on a configuration that its documentation or
  `planned_fits` presents as feasible, or when a memory guard lets a fit die or refuses one
  that would fit. Report one when `planned_fits` or `planned_refits` is off by more than 2x, or
  when a default runs for hours with no cost statement before it starts. Also report one when a
  diagnostic, sensitivity analysis, or plot without refits costs more than the fit it describes,
  or when an analysis with refits costs more per refit than the fit itself. Report one when
  `n_jobs` or thread settings oversubscribe or fail to bound CatBoost, LightGBM, or BLAS
  threads. As a reference, the previous audit's thresholds are in section 4 of
  `library-audit-2026-12-06/README.md`. You may argue that a method's envelope calls for a
  different line, but say so explicitly.
- **Check the documented envelope.** `docs/user-guide/run-time-and-memory.md` and each method's
  page should let a user predict before running whether their data will fit. Report every place
  where the measured envelope and the documented one disagree.
- **Wide and long together.** The previous reviews mostly varied n and p separately. Real
  high-stakes data (EHR, claims, marketing) is often 1M x 300+, with high-cardinality
  categoricals and longitudinal structure. Test at least the point TMLE, one longitudinal route,
  one survival route, and the default sensitivity and refutation calls at the largest joint
  size your machine reaches.

## 8. Workstreams (fan out)

The lead opens one Astra 6.3 high task per row, all in parallel (section 2.3). Each writes its
findings to `external-review/external-follow-up-audit/<id>.md` in the template of section 11
(using provisional ids `<id>-001`, and so on), and hands long runs to Sol 6.2 through briefs.

| id | workstream | scope |
| --- | --- | --- |
| A | Install and docs walkthrough | the PyPI wheel in a clean venv; every README, getting-started, and user-guide example; every notebook in `docs/examples/` (run with a generous per-cell timeout); docs against signatures; `capabilities.md` against `available_methods()` |
| B1 to B6 | End-to-end analyst journeys | one sub-agent per journey (below). Each acts as an external data scientist with messy data, follows only the public docs, and runs the full analysis: ingest, identify, estimate, diagnostics, sensitivity, refute, plot, summary, save, and load. It records every place it was misled, blocked, or given inconsistent output. |
| C | Option crossings | the option-to-option and data-to-design seams of section 5, chosen from `available_methods()` and the support rows |
| D | Support-label scope | the exhaustive row-by-row table of section 6 |
| E | Stress-setting validity | the coverage and bias simulations of section 6 |
| F | Estimator and evidence-chain correctness | recently changed estimator code; the eight-plus study sample |
| G | Sensitivity and refutation | section 6's honesty checks for `cleverly.sensitivity` and `refute()` |
| H1, H2 | Scale envelope | H1 for point, conditional, policy, and mediation families; H2 for longitudinal, survival, and post-fit analyses (diagnostics, sensitivity, refutation, plots) |
| R | Regression of earlier fixes | rerun the repro of every blocker and major in `library-audit-2026-12-06/findings/` on your commit. Report any that still fail, or whose fix covers only the exact repro and misses a close variant (change one dimension: outcome type, arm count, a weights or clusters flag, the design). |

Journeys for B1 to B6 (use synthetic data with known truths, shaped like the real case):

1. **Hospital outcomes.** EHR-like, 200k patients in 120 hospitals of very unequal size, sampling
   weights, 150 covariates including high-cardinality codes, a binary treatment with weak
   overlap in some hospitals, a rare binary outcome, missing outcomes. ATE and risk ratio,
   clustered inference, positivity and balance diagnostics, omitted-variable sensitivity with a
   benchmark covariate, the default refutation tests, and a forest plot.
2. **Marketing uplift.** 1M customers x 300 features, CatBoost, a multi-arm treatment, a
   continuous outcome with heavy tails. ATE per arm, conditional effects with the EP learner,
   a learned targeting rule and its value, exposure ranking, and targeting curves.
3. **Trial with external controls.** A small randomized trial plus a large external cohort:
   adaptive TMLE, its support report, and a comparison with the trial-only estimate.
4. **Treatment over time.** 50k patients, 6 visits, time-varying confounding, censoring and
   death. LTMLE static and dynamic regime contrasts, an MSM, the memory guard, SDR as a check,
   and longitudinal refutations.
5. **Time to event.** 100k patients, exact event times with heavy ties and a competing risk.
   Continuous-time survival curves, RMST, risk ratios at fixed horizons, the discrete-time route
   for comparison, and survival-specific diagnostics and refutations.
6. **Dose and mediation.** A continuous dose with a shift policy, a dose-response curve with a
   simultaneous band, and an interventional mediation analysis on the same data.

For every journey, also record whether a careful non-specialist would come away with a correct
and appropriately hedged conclusion. That judgement feeds the scorecard.

## 9. Severity and confidence

| level | meaning |
| --- | --- |
| `S1` critical | A user following the docs can reach a wrong or overconfident conclusion with no warning. Examples: a wrong estimate or an undercovering interval that reads `supported`; a `supported` label on a configuration its evidence did not measure; a sensitivity bound or refutation that wrongly reassures; a default that runs out of memory or crashes on a documented path; mutation of the user's data. |
| `S2` major | A wrong number that reads `experimental`. A well-posed request that silently returns an approximation to another estimand. A crash on a documented option or a likely input. A scale defect: overhead beyond the method's natural envelope, a default that runs for hours without a prior cost statement, `planned_fits` off by more than 2x, or a guard that lets a fit die. A docs page that leads users to a wrong analysis. |
| `S3` moderate | An inconsistency between sibling surfaces. A raw or misleading error on a likely input. Warning spam, or a missing warning. A mislabelled figure. An inaccurate statement of the documented envelope. |
| `S4` minor | Wording, cosmetic plot issues, docstring drift. |

Confidence: `confirmed` (reproduced with a probe or an exact derivation), `likely` (a strong code
reading, not reproduced), or `suspected` (say what would settle it).

## 10. Evidence standard

Each finding needs the following:

- **Location:** `path/to/file.py:LINE` (or a range) at the pinned commit, with a short code quote.
  For a docs finding, give the page and heading.
- **Why it is wrong:** the promise broken (quote and link the docstring, page, support row, or
  label), and the correct behavior, with the source paper, section, and equation for any theory
  claim. Read sources first-hand, not from memory.
- **Reproduction:** a minimal seeded probe, the command, the observed output next to the expected
  output, and, for simulations, the replicate count and Monte Carlo error.
- **Impact:** which users, entry points, and options are affected, and how the conclusion they
  would draw changes.
- **Suggested fix:** one sentence or a sketch. No patch.
- **Related:** earlier finding ids (`X1xx-Fn`, `CDR-nnn`) it touches, or "none".

## 11. Output: the findings file

Workstream tasks write their files under `external-review/external-follow-up-audit/` in this
template, with provisional ids. Write as you go, so that a task cut short still leaves a useful
file. The lead merges them into one final file,
`external-review/external-follow-up-audit-findings.md`, using this template without changing
headings or field names. It numbers findings `EFA-001`, `EFA-002`, and so on, and keeps a map
from each provisional id to its final id. The ids are never renumbered after that.

When it finishes, the lead delivers everything in the first way that works:

1. Push the branch `external/follow-up-audit-<YYYY-MM-DD>` of `esbraun/cleverly-beta-plans`,
   holding the prompt, the workstream files, probes, briefs, run summaries, and the final
   findings file, and open a pull request against `main` titled
   `External review: follow-up audit findings`. Change no file outside `external-review/`.
2. If pushing is impossible, leave the files in the task's diff and print the final file's
   path.

### Template

````markdown
# External follow-up audit findings

- Auditor: <tool and model name>
- Date: <YYYY-MM-DD>
- cleverly-tmle commit: <full SHA>
- PyPI version checked: <version>
- Machine: <cores, RAM, OS; Python and key package versions>
- Time spent: <approximate hours>; workstreams run: <list>

## Summary

<Five to ten sentences. Can an external data scientist rely on this library for high-stakes work
today? Name the most serious problems, and which areas look sound.>

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| EFA-001 | S1 | confirmed | validity | POINT | <one line> |

(Sort by severity, then id. Lens: seam, validity, or scale. Area: POINT, COND, POLICY, MED,
LONG, SURV, SENS, REFUTE, DIAG, PLOT, LEARN, DATA, RESULT, DOCS, SUPPORT, STUDY.)

## Confidence scorecard

One row per estimator family and per post-fit tool.

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |

## Findings

### EFA-001: <one-line title>

- **Severity:** S1 | S2 | S3 | S4
- **Confidence:** confirmed | likely | suspected
- **Lens:** seam | validity | scale
- **Area:** <tag>
- **Component:** <estimator, option, tool, page>
- **Location:** `src/cleverly/...py:123-140`; `docs/...md#heading`

**What is wrong.** ...

**Why it is wrong.** ...

**Reproduction.**

```python
# minimal seeded probe
```

<observed vs expected; replicates and Monte Carlo SE where relevant>

**Impact.** ...

**Suggested fix.** ...

**Related.** ...

---

## Scale-envelope table

| method or tool | natural complexity (n, p, own dims) | measured overhead exponent n / p | largest completed cell (n x p, learner) | peak RSS and design copies there | documented envelope agrees? | finding |
| --- | --- | --- | --- | --- | --- | --- |

(Mark extrapolated figures with "extrap." and the sizes they came from.)

## Support-label scope table

| support row | dimensions the label conditions on | grid its study measured | unmeasured dimensions a user can vary | probed? | finding |
| --- | --- | --- | --- | --- | --- |

## Journey reports

<One short section per journey: the steps run, where the user was misled, blocked, or given
inconsistent output (with finding ids), and whether a careful non-specialist would reach a
correct, appropriately hedged conclusion.>

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |

## Areas that look sound

<What you checked closely and found no defect in, and how you checked it.>

## Open questions

<Q1, Q2, ...: places where the intended behaviour is unclear and the answer decides whether
something is a defect.>
````
