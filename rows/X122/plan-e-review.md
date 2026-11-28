# X122 part (e) plan review (plan-e.md rev 1)

**Verdict: amend then implement.** Fix the two blockers and the four majors in a rev 2. The amended
screening lesson (B1, M2, M3) and the slow-cell decision (M1) need a short re-review before
implementation starts. The rest can be checked during the implementation review.

Counts: 2 blockers, 4 majors, 4 minors, 1 nit.

Reviewed at cleverly-tmle `f1b5596c`, scikit-learn 1.9.1 (the `uv.lock` version), `.venv/bin/python`.
Scratch scripts sat under `/tmp/claude-0/x122e/review1` and were deleted after the review. Every
command below ran from that directory with the repo venv.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `library.py:32-99`: three candidates and fixed settings; the lasso is `LogisticRegressionCV(penalty="l1", saga, Cs=logspace(-3,2,8), cv=5)` at `:66-79` | true |
| `super_learner.py:181-300`: `library`, `meta_learner`, `n_folds` 10 unless set, `clip`, `random_state` | true (`__init__` at :262) |
| `screeners.py:1-22`: outcome screen with the treatment held fixed; `min_retain` default `min(ceil(n_eff/20), p)` | true. Floor resolved on the whole sample (`_nuisance.py:1577-1617`). `n_eff = min(5 * smallest arm, n)` |
| `methods.py:497-503` `screen_treatment`, `min_retain` | true |
| `plotting/_diagnostics.py:783-863` `learners` draws risk and weight per candidate, one row per nuisance | true. The values are **means over the cross-fitting folds** (docstring :806-809), which bears on m2 |
| `tutorial_semantics/__init__.py:_classify` at line 440 derives refit cells from `REFIT_CALLS` only | true (`REFIT_CALLS` at :224) |
| `test_ctmle_candidate_sequences.py:788-797` uses `l1_ratios=(l1_ratio,)`, `use_legacy_attributes=False` | true |
| scikit-learn 1.8.0 (the `pyproject` floor) has both `l1_ratios` and `use_legacy_attributes`, and `l1_ratios` all ones means L1 | true: sklearn 1.8.0 `_logistic.py` (fetched from the 1.8.0 tag) has `use_legacy_attributes : bool, default=True` at line 1568, and at :1803-1805 all-ones `l1_ratios` selects L1. No CI job tests the floor (`ci.yml:121` runs `locked` or `latest`) |
| the current lasso emits 3 `FutureWarning`s per fit, 90 on a 5-fold default fit | true. `fw.py`: `warnings on current default: 3` (l1_ratios default, `penalty` deprecated, legacy attributes). `deff.py` (default fit, n=1000, 5 folds, seed 7): `seconds 40.8 warnings 90 {'FutureWarning'}` |
| the new form gives the same predictions | true on a seeded draw. `fw.py`: `max abs diff 0.0 allclose rtol1e-10 True`. `C_` changes from `[0.13894955]` (array) to `0.1389...` (scalar) |
| nothing in `src/` reads the lasso's fitted `C_` through the library; `_mechanism_fit` sees a `SuperLearner` (kind "other") | **true only on the SuperLearner path; false for the public lasso used on its own.** See B2 |
| result-neutral for registered studies that use the default library | true for studies that put the lasso inside a `SuperLearner` (`tests/studies/_atmle_laws.py:757`, `conditional_projection.py:671`): predictions are equal. Python module hashes in manifests are recorded and not gated (CLAUDE.md), so no `provenance-revisions.md` row is needed |
| default fit at n=1000, 5 folds, costs about 40 s | true. 40.8 s (above) |
| default floor is 44 at n=1000, p=44, so the default screen keeps every column | true. `screen.py`: arms `[535, 465]`, `default floor 44`, `default kept 44` on 5 seeds |
| `effect.planned_fits(cross_fitting=CrossFitting(n_folds=5), random_state=S)` | **false as written.** See m1 |
| the result records no per-fold kept set | true (no screen record in `src/`). The plan's callback then asserts a per-fold kept set it cannot read. See B1 |
| sensitivity: `robustness_value()` runs on a SuperLearner fit | true. `rv.py`: `RV ok {'rv': 0.4277, 'rva': 0.3842}` (via `result.sensitivity`, as `cross-fitting` calls it) |
| owning-page anchors `cv-tmle.md#what-this-solves`, `point-treatment-tmle.md#covariate-screening`, the nuisance-learners headings, and the three method-evidence pages exist | true |

## Findings

### B1. blocker: the screen drops two real confounders, so the planned assertion and reading are false

The screen fits a **linear** lasso (main terms and treatment interactions) on residuals after the
treatment basis (`screeners.py:10-17`; `point-treatment-tmle.md#covariate-screening`). In
`nonlinear_bounded_dgp` (`synthetic.py:713-723`), `medication_burden` (W3) enters the outcome only
through `tanh(W3*W4)`, and `age` (W4) only through that product and `tanh(|W4|)`. For independent
standard-normal covariates, both terms have zero linear correlation with W3 and W4. Both are
confounders: the propensity holds `0.5*W2*W3` and `0.3*1(W4>0)` (`synthetic.py:620`).

Command `python screen.py` (navigation_data n=1000, 40 seeded noise columns,
`screen_by_outcome(..., min_retain=4)`):

```text
7  min4 kept 11 program kept [True, True, False, False] noise kept 9
11 min4 kept 4  program kept [True, True, False, False] noise kept 2
1  min4 kept 15 program kept [True, True, False, True]  noise kept 12
2  min4 kept 4  program kept [True, True, False, False] noise kept 2
3  min4 kept 4  program kept [True, False, False, False] noise kept 3
```

So:

- Section 4's assertion "the screening fit kept the four program columns in every fold" fails on 5
  of 5 seeds. The result also records no per-fold set (section 3.1 says so itself), so the
  assertion cannot be written as stated.
- The planned reading, "the screen keeps what predicts the outcome with the offer held fixed",
  read beside a demo where it keeps noise and drops `medication_burden`, teaches the reader that
  the screen finds the outcome's predictors. It finds linear ones only. Section 2's bullet has the
  same gap.
- The page would then show a fit whose treatment model omits two confounders. Its consistency rests
  on the shallow booster alone, and its interval needs that booster's error to be
  $o_P(n^{-1/2})$, which the owning page says a data-adaptive regression does not give. No
  registered study and no probe covers it (see M3).

Remediation: rewrite the lesson around what the screen does on this law, and make that the page's
failure mode (M2). The screen sees only straight-line relations, so it drops `medication_burden`
and usually `age`, which are confounders, while noise columns pass. Print the whole-sample kept set
from `screen_by_outcome`, and say that the fit screens each training set and records no set.
Compare the screened and unscreened estimates with the truth, and read their repeated-draw
behaviour from the probe (M3). In section 2, add "linear" (main terms and their products with the
treatment). Replace the callback assertion with what the data support: the whole-sample screen
keeps fewer than 44 columns (the nonzero witness), it keeps `discharge_risk`, and it drops
`medication_burden` (a nonzero witness that a "keeps all confounders" claim would fail).
Alternatively, keep a pure-noise demo only on a law whose confounders enter the outcome linearly,
and say why. `navigation_data` is not such a law.

### B2. blocker: the `default_library` change breaks the public lasso used as a treatment learner

`describe_mechanism` (`src/cleverly/estimators/_mechanism_fit.py:189-193`) records every fold's
treatment fit (`_nuisance.py:1403,1438`). For a `LogisticRegressionCV` it reads
`float(getattr(final, "C_", ...)[0])`. With `use_legacy_attributes=False`, `C_` is a Python float
(`fw.py`: `new C_ 0.13894954943731375`), so indexing raises. `default_library` is public
(`learners/__init__.py`). After the change, passing its lasso on its own, as
`ModelSpec(treatment_learner=dict(default_library("classification"))["lasso"])`, fails every fit.

- `python mech.py` (the planned estimator, fitted, then `describe_mechanism`):
  `describe_mechanism raised TypeError 'float' object is not subscriptable`.
- `python mech2.py` (a cross-fitted TMLE fit with that pipeline as `treatment_learner`, n=500):
  `fit raised TypeError 'float' object is not subscriptable`.

The plan's claim in 3.3 holds only on the SuperLearner path. (Any user `LogisticRegressionCV` with
`use_legacy_attributes=False` already crashes here today. The plan would ship that crash inside the
library's own default.)

Remediation: in the same change, make `describe_mechanism` read `float(np.ravel(C_)[0])`. Check
that the recorded `penalty` / `l1_ratio` stay correct for `LogisticRegressionCV`, which takes
`l1_ratios`, not `l1_ratio`. Today `_resolved_penalty` (`sensitivity/_mechanism_stack.py:266-276`)
would read `penalty="deprecated"` with `l1_ratio=None` as `"l2"`. The `cv_penalty` refusal at :287
fires first, so no current output moves, but record that. Add a unit test that fits
`dict(default_library("classification"))["lasso"]` as a standalone treatment learner, and a test
that `describe_mechanism` accepts both attribute layouts. scope.md routes a code finding to X123 or
X124, not a docs PR. Either land 3.3 plus this fix as its own small code PR first (recommended), or
state the exception in the plan. Keep the plan's prediction-equality test.

### M1. major: the slow-cell rule is not shown to be needed, and as specified it can hide a cheap cell

**Need.** Section 3.2 considers only a cheaper library. A cheaper route that keeps the shipped
default exists: fit the default `SuperLearner` itself once per nuisance on the whole sample. That
is the same learner the TMLE default builds (`SuperLearner(task, n_folds=5, clip=(0,1))`,
`nuisance-learners.md` "The default learner"). Then print and plot its risks and weights
(`plotting.learners(sl.diagnostics_)`), and carry the cost lesson with `planned_fits` (10 fits,
180 candidate fits, below). `python slfit.py` (n=1000, seed 7):

```text
classification 4.5 s {'hist_gradient_boosting': 0.319, 'random_forest': 0.0, 'lasso': 0.681}
regression 3.8 s {'hist_gradient_boosting': 0.562, 'random_forest': 0.405, 'lasso': 0.033}
```

This takes 8.3 s in the fast tier, with no shared-infrastructure change. It does not give the
default TMLE estimate on the page's draw. The probe already runs the full default fit, so its
repeated-draw behaviour can still be quoted. The rule is needed only if the page must print the
full default TMLE estimate. Decide that explicitly. `example-notebooks.md` "Own one notebook" tells
authors to report shared-infra changes. Pre-approval holds only when need is confirmed, and this
review does not confirm need while the alternative is open.

**If the rule is kept**, the plan's guards are not enough:

- The pin test does not guard it. `SLOW_CELLS` and `REFIT_CELLS` live in the same author-owned
  module, so declaring a cell slow and pinning it is one edit by one author. Any cheap cell could
  leave the fast tier's execution and output comparison. Put the allow-list in the shared test file
  (for example `DECLARED_SLOW = {"learner-choice": {"default-fit": "..."}}` in
  `test_documentation_runtime.py`), so a new entry needs a shared-file review.
- Add a witness that fails a cheap declared cell. Every committed notebook stores each cell's
  `metadata.execution` timestamps (`iopub.execute_input`, `shell.execute_reply`). Assert that a
  declared cell's stored duration is at least, say, 20 s. Mutation control: a synthetic notebook
  whose declared cell has a 1 s stored duration must fail.
- Allow at most one declared cell per notebook, and require it to call `estimate` or `fit`.
- API: `refit_cells(path)` has no way to receive a declaration for the synthetic notebook in the
  planned mutation test. Specify the signature (for example `_classify(path, declared=...)`), with
  the runtime passing the allow-list.
- Docs: also amend the code-cell rule "Pass explicit, cheap learners to every fit"
  (`example-notebooks.md:247`) and the package docstring's "No cell is tagged: the rule reads only
  the code that the execution stamp covers" (`tutorial_semantics/__init__.py:40`), which the rule
  contradicts. A paragraph under "Refit cells" alone leaves both stale.

### M2. major: no failure-mode lesson, and the index row has no "mistake it shows"

The examples index's "Find the example for your problem" table has a required third column, "the
mistake it shows" (`docs/examples/index.md:19-21`). `example-notebooks.md:97-131` keeps the
failure mode the index names, either on the main path or as `failure-mode` under Go deeper. Every
comparable page has one (`cross-fitting` `failure-mode-heading`, `collaborative-tmle` and
`point-treatment-tmle` `failure-heading`). Section 3.1 and section 7 name no mistake.

Remediation: name the mistake, and give it a `failure-mode` cell with its reading. A natural one,
backed by B1's evidence: a covariate screen that sees only straight-line relations drops
confounders whose effect on the outcome is curved, leaving the fit to the outcome model alone. Put
it under Go deeper (it is not the page's main point) and read it from the probe (M3). Write the
index row's third column to match.

### M3. major: the probe leaves out the fits whose readings need it

Section 5 sweeps only the default and declared fits. The page also shows the screened and
unscreened 44-column fits. Under B1, the screened fit omits real confounders, so a reading of its
estimate against the truth needs a sweep: the code-cell rule on intervals that miss needs at least
60 draws before calling a miss noise. On two seeds, every fit landed below the truth.
`python scrfit.py`:

```text
7  screen False psi 0.1468 se 0.0116 truth 0.1629 z -1.38   7.8 s
7  screen True  psi 0.1491 se 0.0099 truth 0.1629 z -1.39   8.6 s
11 screen False psi 0.1509 se 0.0118 truth 0.1629 z -1.01   7.9 s
11 screen True  psi 0.1547 se 0.0102 truth 0.1629 z -0.81   8.8 s
```

The default fit gave z = (0.1471 - 0.1629) / 0.0096 = -1.65 on seed 7 (`deff.py`). This is not
evidence of bias, but it is the reason to measure.

Remediation: per draw, also record the unscreened and screened 44-column fits exactly as the page
configures them (psi, SE, covers, and the whole-sample kept set as 44 booleans, so `summary.log`
can give the share of draws that keep each program column). Record the discrete fit's pick per
fold. Record each model's argmax-weight candidate, so a "carries the model" reading can be
qualified under the 90%-of-draws rule (`example-notebooks.md:277`). Record the share of fitted
probabilities at the `g_bounds`, beside the smallest. Each extra fit costs about 8 s, so the cost
rises to about 65 s per draw, about 3.6 CPU-h and about 1.2 h on 3 processes.

For configuration identity, have the probe import one configuration function (or a literal copy)
and record a fingerprint of each method (for example `repr` of the `TMLEMethod`). Have the callback
assert it equals the page namespace's method, so the probe cannot drift from the page. 200 draws
is adequate: coverage MC SE is about 0.015 and the relative SE of SD/SE is about 5%. Keep the
plan's rule of naming measured under-coverage when the MC interval excludes 0.95. Use seeds
disjoint from the page seed S.

### M4. major: the docs list misses gated and stale places

- `tests/docs_map.py`: section 7 says the notebook "falls under the existing `docs/examples/`
  area". No such area exists. Every reader-facing page must be named by an area's `pages` or `see`,
  or by `STANDALONE_PAGES` (`tests/unit/test_docs_map.py:69-74`,
  `test_every_reader_facing_page_is_reachable`), so the fast tier fails. Add
  `EX + "learner-choice.ipynb"` to the "nuisance learners" area's `see` (`docs_map.py:291-296`).
- `docs/examples/index.md:7-8`: "Twenty-one examples use simulated data ... The twenty-second uses
  real birth records" becomes wrong. Also add the methods-table row with a method and reference
  column (section 7 lists it) and the mistake column (M2).
- `docs/README.md:18,38`, "The examples contract": "carries twenty tutorials" and "Fourteen follow
  one health program". Update the counts (they are already behind main), or state why not.
- `example-notebooks.md` code-cell rule exception (M1), if the rule is kept.
- Picked up automatically and need no edit: `tests/documents.py` `NOTEBOOKS`/`READER_FACING` (glob),
  `TUTORIALS` discovery, and the prose ledger (needs `python -m tests.prose --update`, which the
  plan lists).

### m1. minor: the `planned_fits` call is refused

`python pf.py` with the plan's call:
`MethodConfigurationError: unsupported tmle option(s): ['cross_fitting']`. Use
`effect.planned_fits(method=<the default-fit TMLEMethod>)`, or the shortcuts
`planned_fits(n_folds=5, random_state=S, q_bounds=(0.0, 1.0))`. Those print
`PlannedFits(fits=10, candidate fits=180, exact)`, with 90 candidate fits per model, which matches
section 4's arithmetic, 3 x (5 + 1) x 5. Say in the reading that candidate fits do not count the
lasso's own 5-fold search over 8 penalties or the forest's 300 trees.

### m2. minor: the discrete-fit assertion reads fold-averaged weights

`NuisanceModelReport.learner_weights` and `learner_risks` are means over the cross-fitting folds
(`plotting/_diagnostics.py:806-809`). With `meta_learner="discrete"`, each of the 5 folds picks its
own candidate, so the mean weight is 1 on one candidate only when all folds agree. Assert instead
that every mean weight is a multiple of 1/5 and equals the share of folds that picked that
candidate, or read the folds. Write "in most folds" if they disagree.

### m3. minor: state both tier budgets

Fast tier, estimated from the timings above: declared fit 11.7 s, discrete fit about 12 s (it fits
the same candidates), screening fits 16.4 s (`scrfit.py`, not cheap), plus about 5 s for the other
cells. That is about 45 s, or about 53 s with the M1 alternative, against the 60 s limit. Measure
it, and drop the discrete fit's second ensemble or reuse folds if it is near the limit. Slow tier:
the default fit takes 41 s, and `refute` with 3 tests and 5 replicates refits the declared fit 15
times, about 175 s. That gives about 216 s of the 5-minute budget. Write both totals into the plan.

### m4. minor: put refutation and method-evidence first under Go deeper

The outline lets refutation and `method-evidence` *open* Go deeper (`example-notebooks.md:114,117`).
The comparable pages place them right after `interpret` or first under Go deeper (heading orders of
`cross-fitting`, `collaborative-tmle`, `point-treatment-tmle`). The plan puts both last, after
screening and discrete. Reorder: refutation, method-evidence, then the lessons.

### n1. nit: say why no provenance row is needed

Add one sentence to 3.3: Python module hashes in study manifests are recorded and not gated, so the
`library.py` edit needs no `tests/canonical/provenance-revisions.md` row. The equal-prediction test
is the witness of result-neutrality.

## Answers to the open questions

1. **Slow-cell rule vs stored output only.** Neither by default. The whole-sample default
   `SuperLearner` fits (8.3 s, M1) show the shipped library's weights and risks in the fast tier
   with no infra change. Static-only is worse, as the plan says. Adopt the rule only if the page
   must print the full default TMLE estimate, and then with M1's guards: a shared allow-list, a
   stored-duration witness, and one cell per page.
2. **n = 1,000.** Agree. It keeps the default fit at 41 s and the probe affordable. State it in the
   data step, since the program's other pages use other sizes.
3. **Five outer folds.** Agree, shared with the declared fit and stated in the reading. Say that the
   package default is ten (`cv-tmle.md`, "What this solves" table).

## Checks with no finding

- Statistical claims of section 2 other than screening: the product-rate and overlap conditions,
  cross-fitting and the Donsker term, and the Super Learner oracle wording ("about as well as the
  best blend" for the squared-error outcome model, the treatment-model caveat by link, no
  consistency claim) match `cv-tmle.md` and `nuisance-learners.md` "What the oracle result covers".
- Sensitivity choice: `robustness_value()` with a link to `point-treatment-tmle.ipynb` is the table
  row for a page that refits another page's law, estimand and method, and it runs on a SuperLearner
  fit (`rv.py`).
- No causal graph is needed. The page changes learners, not identification.
- Method-evidence links exist and describe what the plan says (`stacked-point-treatment-cv-tmle`:
  this law at 500 rows with an overfit tree, as `cross-fitting` cites it; `few-cluster-adaptive-learners`:
  the default library on clustered laws).
