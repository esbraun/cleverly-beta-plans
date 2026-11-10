# Deep review brief: estimators, validation, sensitivity analyses, and plots of `cleverly`

You are an independent reviewer. Your job is to find defects in the statistical library
`cleverly` (repository `esbraun/cleverly-tmle`) and write them up in one Markdown file in a fixed
format. You do not fix anything. The project's own agents will triage and fix what you find, so
every finding must stand on its own: a reader who has not seen your session must be able to
locate the code, see why it is wrong, and check your claim.

This brief is self-contained. You need no other context from the project, though the files it
points to will help.

## 1. Ground rules

- **Read-only on the library.** Do not edit, commit, push, or open pull requests or issues in
  `esbraun/cleverly-tmle`. The only file you write into a repository is your findings file in
  `esbraun/cleverly-beta-plans` (section 10).
- **Probes are allowed and encouraged.** You may write and run small scripts that import
  `cleverly`, to confirm a suspected defect. Keep them outside both clones (for example in
  `/tmp/cdr-probes/`). Keep each probe small: n at most about 10,000, under about 4 GB of memory,
  and under about 10 minutes. Paste every probe you rely on into its finding.
- **Do not run the full test suite or regenerate studies.** The suite and the registered studies
  take hours on a laptop-class machine. You may run targeted tests, for example
  `pytest -q tests/unit/test_plotting_curves.py`, or `pytest -q -k <name>`.
- **Record the commit.** Review one commit of `cleverly-tmle` `main` and write its SHA in your
  findings header. Every `file:line` you cite refers to that commit.
- **Report, do not soften.** If something is wrong, say so plainly and say how sure you are. If
  you could not confirm it, say that too; an unconfirmed but well-argued suspicion is useful.

## 2. Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle.git
git clone https://github.com/esbraun/cleverly-beta-plans.git
cd cleverly-tmle
git rev-parse HEAD            # record this SHA
uv venv --python 3.13 && uv pip install -e ".[dev,docs]"
.venv/bin/python -c "import cleverly; print(cleverly.__version__)"
```

If `uv` is unavailable, `python3.13 -m venv .venv && .venv/bin/pip install -e ".[dev,docs]"`
works. R is not needed; the R comparator runs are recorded as committed artifacts.

## 3. What the library is

`cleverly` is a Python package for causal inference built around targeted minimum loss-based
estimation (TMLE) and the related efficient plug-in (EP) learner. Users declare a causal question
(treatment, outcome, covariates, an intervention, a target parameter), and the library fits
nuisance models with a super learner, targets the initial fit along a least-favourable submodel,
and reports the estimate with influence-curve-based inference. It covers point-treatment effects,
longitudinal treatments, survival and competing risks, stochastic and dynamic interventions,
dose-response curves, conditional effects (CATE), MSM projections, and sensitivity analyses.

Design commitments you should know, because they change what counts as a defect:

1. **TMLE first.** Non-TMLE estimators (IPW, g-computation, one-step) exist only as auxiliary
   tools: baselines, nuisances, diagnostics, comparators.
2. **Refuse rather than approximate.** When a combination of options is well-posed but not
   supported, the library is meant to raise an explicit refusal that explains what is missing,
   not to return an approximation to a different estimand. A silent approximation is a defect; an
   explicit refusal is not.
3. **Inference is only reported where it is licensed.** Intervals are withheld, with a stated
   reason, where no theory or registered study supports them. An interval or band that is shown
   without that support is a defect.
4. **No backward compatibility.** The public API and saved artifacts may change between versions.
   Do not report compatibility breaks.
5. **Every shipped method has recorded evidence** of two independent kinds: exact-law instruments
   (Gateaux derivatives, remainder identities, exact checks on discrete laws, deliberate-mutation
   controls) and registered Monte Carlo validation studies whose artifacts are committed and whose
   verdicts the fast test suite recomputes. Where a maintained R package exists, a comparator run
   checks agreement with it.

## 4. Repository map

| path | what it holds |
| --- | --- |
| `src/cleverly/estimators/` | point-treatment estimators: `tmle.py`, `ctmle.py` (collaborative), `drtmle.py`, `ep.py`, `dose_response.py`, `direct_effect.py`, `composite.py`, `targeting.py`, `iptw.py`, `_nuisance.py` |
| `src/cleverly/fluctuation/` | least-favourable submodels, one-step and iterative targeting, score equations |
| `src/cleverly/inference/` | influence curves, delta method, cluster variance, bootstrap, multiplier bands, result objects |
| `src/cleverly/targets/` | target parameters and their efficient influence functions |
| `src/cleverly/interventions/` | static, dynamic, stochastic, shift, incremental interventions |
| `src/cleverly/longitudinal/` | longitudinal TMLE (sequential regressions), SDR, IPSI, hazards, survival, separable effects, MSMs, ratio trimming |
| `src/cleverly/learners/` | super learner, cross-fitting, density and density-ratio learners, GLMs, screeners |
| `src/cleverly/effect_curves.py`, `dose_response.py`, `effect_modification.py`, `msm.py`, `targeting_curves.py`, `variable_importance.py` | curve-valued and post-fit functionals |
| `src/cleverly/sensitivity/` | E-values, omitted-variable bounds, marginal sensitivity, positivity, missingness, balance, simulated confounding |
| `src/cleverly/validation/` | refutation tests, score checks, simulation and plasmode tools, nuisance diagnostics |
| `src/cleverly/plotting/` | every figure: forest, curve, sensitivity, confounding, overlap, targeting, weights, balance, zipper, calibration, learners, repeats, bootstrap, influence |
| `src/cleverly/_support.py`, `_support_rows.py`, `_inference_status.py` | support labels: which configurations a study covers and which kinds of inference it licenses |
| `tests/unit/` | fast tests, including exact-law and mutation checks and the verdict recomputation (`test_method_evidence.py`) |
| `tests/canonical/<study>/` | registered validation studies: declaration, driver, committed artifacts, `manifest.json` |
| `tests/studies/` | study laws (data-generating processes), property definitions, support cases |
| `tests/discrete_law*.py` | exact discrete laws used by exact-law checks and as study truths |
| `docs/technical-reference/` | the statistician's reference: estimands, conditions, evidence per method |
| `docs/technical-reference/method-evidence/` | one page per validated method, `validation-grid.md`, and `how-to-read.md` (verdict rules) |
| `docs/technical-reference/evidence.md` | which instrument covers which estimand, and what is missing |
| `docs/user-guide/`, `docs/examples/` | user pages and tutorial notebooks (the notebooks are rendered with stored outputs, including plots) |
| `docs/architecture-invariants.md` | cross-module rules the code must keep |
| `docs/development/testing-strategy.md`, `method-benchmarking.md` | how studies are designed, declared, and read |

The source is large (about 190,000 lines under `src/`). Section 6 says how to spend your time.

## 5. What to review

Work through the four areas below. Each lists the questions that matter most; do not limit
yourself to them.

### 5.1 Estimators (area tags `EST`, `IF`, `INF`, `LRN`, `LONG`, `SURV`)

For each estimator you inspect, derive or look up the efficient influence function (EIF) of its
target and check the code against it.

- **Targeting.** Is the clever covariate the right one for the target and the intervention
  (including stochastic, shift, and incremental interventions, and missing-outcome or censoring
  weights)? Is the fluctuation on the right scale (logistic for bounded outcomes, with the outcome
  rescaled to [0, 1] and back correctly)? Does iterative targeting stop on a sensible criterion
  (score below a tolerance tied to the standard error, for example `se / (sqrt(n) log n)`), and is
  non-convergence reported rather than ignored? Does the targeted fit solve the EIF score equation
  it claims to solve?
- **Influence curves and variance.** Is the EIF centred correctly? Are the pieces evaluated at the
  targeted fit, not the initial one? Under cross-fitting, is each row's influence-curve
  contribution computed with nuisances that never saw that row? For clustered data, are
  contributions summed within cluster before the variance? Is the delta method right for
  risk ratios, odds ratios, and other transforms (log scale, correct Jacobian)? Are degrees of
  freedom or small-sample corrections applied where claimed?
- **Propensity bounding and truncation.** Where are propensity scores bounded, at what default,
  and is the bound applied consistently in the clever covariate, the influence curve, and
  diagnostics? Does truncation silently change the estimand without saying so?
- **Nuisance fitting.** In the super learner and cross-fitting code, look for information leakage
  across folds, fold reuse between the learner-selection layer and the targeting layer,
  stratification errors with rare outcomes or rare treatments, and wrong handling of weights.
- **Longitudinal and survival.** Check sequential (iterated conditional expectation) regressions:
  correct node ordering, correct conditioning on the regimen and on remaining uncensored, correct
  cumulative weights, correct handling of absorbing outcomes and competing events, hazard-to-survival
  conversions, and monotonicity where the estimand requires it.
- **Specialised estimators.** C-TMLE candidate sequences and selection; DR-TMLE (doubly robust
  inference); CV-TMLE fold handling; adaptive TMLE; the EP learner for CATE; dose-response
  curves and their simultaneous bands; MSM projections; IPSI and modified treatment policies.
- **Edge cases.** Constant columns, a treatment level with no units in a fold, outcomes at the
  bounds, perfect separation, very small n, categorical labels, missing values. Does the code
  refuse with a clear message, or does it produce NaN, a wrong number, or a misleading result?

### 5.2 Validation and evidence (area tags `VAL`, `STUDY`, `SUPPORT`)

The library's claims rest on its registered studies. A study that cannot fail proves nothing.

- **Truths.** For a study you inspect (`tests/canonical/<study>/` and its law under
  `tests/studies/`), is the true parameter value computed correctly from the data-generating law?
  Is it the same estimand the estimator targets (same intervention, same population, same scale)?
  Is a Monte Carlo truth computed with enough draws that its error is negligible next to the
  tolerances?
- **Controls.** Does each deliberate-mutation or negative control actually move the statistic it
  is meant to move? A control whose effect vanishes at the truth (for example a sign error in a
  term that is zero under the study law) cannot detect the defect it claims to guard against.
- **Verdict rules.** Read `docs/technical-reference/method-evidence/how-to-read.md`. Are the
  coverage, bias, and standard-error-ratio rules sound? Are pass probabilities and replication
  counts adequate, and is multiplicity across many cells handled? Can a cell pass because its
  tolerance is wide relative to the effect it should detect?
- **Recomputation.** Does `tests/unit/test_method_evidence.py` recompute verdicts from the
  committed artifacts in a way that could catch a regression, or does it only re-read stored
  verdicts?
- **Support labels.** The support rows in `src/cleverly/_support_rows.py` and the inference status
  registry say which configurations a study covers. Is there a configuration that reports
  intervals while no study row or theory covers it? Does a support row cover more than its study
  actually ran (wider n, other learners, other interventions)?
- **Docs versus evidence.** Do `docs/technical-reference/` pages and the validation grid claim
  more than the artifacts show (for example "comparator-backed" without a comparator run, or
  coverage claims at sample sizes the study did not run)?
- **Refutation and score checks.** In `src/cleverly/validation/`, are the refutation tests
  (placebo treatments, random common causes, subset checks) and score checks correctly calibrated
  under the null, and do they report what they measure?

### 5.3 Sensitivity analyses (area tag `SENS`)

Check each method in `src/cleverly/sensitivity/` against its primary source.

- **E-values** (VanderWeele and Ding, 2017): the formula, the conversions for odds ratios, hazard
  ratios, and continuous outcomes, the confidence-limit E-value, and the handling of estimates
  below 1 or intervals that include the null.
- **Omitted-variable bounds** (Chernozhukov, Cinelli, Newey, Sharma, Syrgkanis, "Long Story Short",
  2022 and later versions): the bias bound, its use of the Riesz representer, the benchmark
  calibration (`gain_y`, `gain_d`), the direction of adjustment, and the confidence bounds.
- **Marginal sensitivity models, positivity, missingness, balance, simulated confounding:** are
  the bounds valid for the stated estimand, monotone in the sensitivity parameter where they
  should be, correct at the boundary values (parameter equal to 1 or 0 gives the unadjusted
  result), and is the robustness value or tipping point computed on the right scale?
- Does any sensitivity routine report an interval with coverage claims it has no evidence for?

### 5.4 Plots (area tag `PLOT`)

Read `src/cleverly/plotting/` and look at the rendered figures in `docs/examples/plots.ipynb` and
the other notebooks (stored outputs). You may also render figures from small fitted examples.

- Does every interval or band drawn come from the result object, and does the figure say which
  kind it is (pointwise interval or simultaneous band)? Is a withheld interval left undrawn, with
  the reason shown?
- Are ratio estimates drawn on a log scale, with the null line at 1, and differences with the null
  line at 0?
- Are axes, units, labels, legends, and tick formats right? Is the sign or direction of an effect
  ever flipped? Are curves sorted along their x-axis? Do overlap and weight plots show the
  quantities they name (propensities by arm, cumulative versus per-time weights)?
- Is the colour palette distinguishable for colour-blind readers (see
  `plotting/palette-validation.txt`)? Are figures legible in the notebook outputs?
- Is the plotting module's own documentation correct (function tables, parameter docs)?

### 5.5 Also report

Anything else you notice that could make a user's result wrong or misleading: a default that
quietly changes the estimand, a summary table that labels a column wrongly, a warning that never
fires, a refusal message that names the wrong cause. Docs prose style is out of scope unless a
sentence states something false.

## 6. How to spend your time

Breadth first, then depth. Suggested order:

1. Read `README.md`, `docs/technical-reference/index.md`, `docs/technical-reference/evidence.md`,
   and `docs/technical-reference/method-evidence/how-to-read.md` (about an hour).
2. Go deep on the core point-treatment TMLE path (`estimators/tmle.py`, `fluctuation/`,
   `inference/influence.py`, `inference/delta.py`, `targets/builtin.py`), because most other
   methods build on it.
3. Then longitudinal and survival TMLE, the EP learner and CATE, dose-response, and C-TMLE.
4. Then sensitivity and plotting, which are smaller and easier to check fully.
5. Then sample at least five registered studies across different families, and audit each one's
   truth, controls, and verdict rules end to end.

Write findings as you go, so that a session cut short still leaves a useful file.

## 7. What is already known (do not report these as new)

The project records some limits on purpose. Before reporting, check whether the issue is already
named in `docs/technical-reference/scope-and-refusals.md`, `hard-stop-review.md`,
`natural-extension-verdicts.md`, `evidence.md` (section "What this table says is missing"), or
the method's own evidence page. Examples:

- DR-TMLE with a gradient-boosting propensity and a wrong outcome model has a recorded bias; it is
  documented as a property of the method, not a code defect.
- Some C-TMLE per-arm intervals are withheld on purpose.
- The adaptive TMLE study carries a named exception for one cross-fitted bias cell.

Report a known limit only if the docs understate it, describe it wrongly, or the code does not
match what the docs say.

## 8. Severity scale

| level | meaning | examples |
| --- | --- | --- |
| `S1` critical | A user can get a wrong point estimate, a wrong interval, or a false validation verdict on a supported, documented path, with no warning. | wrong EIF term; cross-fit leakage; a study truth computed for a different estimand; a band drawn as simultaneous when it is pointwise |
| `S2` major | Wrong or misleading output in a narrower case, or a validation claim that is not supported by its evidence. | wrong delta-method Jacobian for one contrast; a control that cannot fail; support row wider than its study; sensitivity bound wrong at a boundary |
| `S3` moderate | A defect that is unlikely to change a conclusion but is still wrong, or a missing refusal or warning. | NaN instead of a refusal on an edge case; mislabelled axis; a convergence failure reported only in a log |
| `S4` minor | Correctness-adjacent clarity issues. | misleading docstring; inconsistent default between two entry points; figure legend unclear |

Give each finding a **confidence**: `confirmed` (you reproduced it with a probe or an exact
derivation), `likely` (strong code reading, not reproduced), or `suspected` (worth a look; say
what would settle it).

## 9. Evidence standard

Every finding needs:

- **Location:** one or more `path/to/file.py:LINE` references (or `LINE-LINE` ranges) at the
  recorded commit, with a short quote of the relevant code.
- **Reasoning:** why it is wrong, with the correct formula or behaviour. Cite the source paper,
  section, and equation for any theory claim. Do not work from memory where you can check.
- **Reproduction** when you have one: the probe code (minimal, seeded), the command, and the
  output you saw next to the output you expected.
- **Suggested fix:** what should change, in a sentence or a short sketch. Do not write a patch.

## 10. Output: the findings file

Write exactly one file: `external-review/codex-deep-review-findings.md` in your clone of
`esbraun/cleverly-beta-plans`. Use the template below without changing its headings or field
names, so the project can parse it. Number findings `CDR-001`, `CDR-002`, and so on, in the order
you write them; do not renumber. Order within the file does not need to follow severity; the
summary table does that.

When you finish, deliver the file in the first way that works:

1. Commit it on a new branch `codex/deep-review-<YYYY-MM-DD>` in `esbraun/cleverly-beta-plans`,
   push the branch, and open a pull request against `main` titled
   `External review: Codex deep review findings`. Change no other file.
2. If you cannot push, leave the file in your workspace and print its full path, so the person who
   started you can copy it in.

### Template

````markdown
# Codex deep review findings

- Reviewer: <tool and model name>
- Date: <YYYY-MM-DD>
- cleverly-tmle commit: <full SHA>
- Time spent: <approximate hours>
- Brief: external-review/codex-deep-review.md

## Summary

<Three to eight sentences: overall assessment, the most serious problems, and which areas look
sound.>

| id | severity | confidence | area | title |
| --- | --- | --- | --- | --- |
| CDR-001 | S1 | confirmed | EST | <one-line title> |

(Sort this table by severity, then by id.)

## Findings

### CDR-001: <one-line title>

- **Severity:** S1 | S2 | S3 | S4
- **Confidence:** confirmed | likely | suspected
- **Area:** EST | IF | INF | LRN | LONG | SURV | VAL | STUDY | SUPPORT | SENS | PLOT | DOC | API
- **Component:** <estimator, study, sensitivity method, or plot function name>
- **Location:** `src/cleverly/...py:123-140`, `tests/canonical/<study>/...:45`

**What is wrong.** <The defect in plain terms: what the code does.>

**Why it is wrong.** <The correct behaviour or formula, with a cited source (author, year,
section or equation) where theory is involved.>

**Evidence.**

```python
# quoted code at the recorded commit, trimmed to the relevant lines
```

**Reproduction.** <Probe code, command, observed versus expected output; or "not reproduced"
and what would settle it.>

**Impact.** <Who is affected: which entry points, options, or studies, and how the result is
wrong (bias, undercoverage, mislabelled figure, false pass).>

**Suggested fix.** <What to change. No patch.>

**Related.** <Other CDR ids, docs pages, or known limits this touches; "none" if none.>

---

## Coverage

| area | files or components reviewed in depth | skimmed | not reviewed |
| --- | --- | --- | --- |
| Estimators | | | |
| Validation and studies | <list each study audited by directory name> | | |
| Sensitivity | | | |
| Plots | | | |

## Areas that look sound

<Short list of components you checked closely and found no defect in, with what you checked.
This tells the project where not to spend triage time.>

## Open questions

<Questions for the maintainers where the intended behaviour is unclear and the answer decides
whether something is a defect. Number them Q1, Q2, ...>
````
