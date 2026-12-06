# X172-F1 fix plan: a continuous negative control on a fit with a classifier outcome learner

Finding: [X172-F1](../../../../external-review/library-audit-2026-12-06/findings/X172-F1.md).
Code branch (cleverly-tmle): `claude/project-thread-hl16lg`, one PR with X172-F2.

## The defect

`_control_estimator` (`validation/refute.py:5208`) keeps the fit's classifier for a continuous
control on a point fit, which has no pseudo-outcome learner; scikit-learn classifiers then raise
`Unknown label type: continuous` inside the control refit, after the other tests' refits, and
`planned_refits` accepts the request. CatBoost's classifier happens to run because it accepts soft
labels on the bounded scale.

## Options

**A. Refuse in preflight.** A new `refute_refusal` rule: a non-binary negative control (or
`future_treatment` control) on a point fit whose outcome learner is classification-only
(`_classification_only_learner`) refuses with `IMPLEMENTATION_GAP`, naming the remedies (a binary
control, a fit with a regression-capable outcome learner or the default library). Smallest change;
withdraws the test from every classifier pipeline, CatBoost's included, which runs today.

**B. Fit the classifier on the bounded scale by the exact soft-label identity (recommended).**
With bounds `[l, u]`, the control's scaled target `y* = (y - l)/(u - l)` lies in `[0, 1]`, and the
TMLE initial fit for a bounded continuous outcome minimises the logistic cross-entropy
`-sum_i w_i [y*_i log q_i + (1 - y*_i) log(1 - q_i)]` (Gruber and van der Laan 2010). That loss is
exactly the weighted binary log-loss of the stacked sample `{(x_i, 1, w_i y*_i), (x_i, 0,
w_i (1 - y*_i))}`. So a classifier that accepts `sample_weight` fits the control by its own loss,
and `predict_proba[:, 1]` estimates `E[y* | A, W]`. The control estimator wraps the fit's
classifier in a small private adapter that stacks, fits with weights and predicts the class-1
probability; the adapter carries the classifier's family marker so the support reading is
unchanged.
- Bounds: a continuous control on a classifier fit always takes its observed range, also on an
  in-sample fit with no `q_bounds`, because the classifier needs the `[0, 1]` scale; the report's
  bounds clause already prints them.
- A classifier without `sample_weight` support: rule A's refusal, before any refit.
- The detail names "the fit's outcome classifier, fitted on the control's bounded scale by
  weighted soft labels", replacing the false "pseudo-outcome learner" wording on point fits.
- Cost: twice the rows for the control's outcome fits (one refit of one test).
- Scope of the claim: the control fit is a different learner configuration from the fit's own
  outcome fit (as the longitudinal swap already is); the scope reading is the control fit's own
  (`refute.py:6972-6986`), so no verdict row covers a classifier on a continuous control unless
  its configuration matches one.

Recommendation: B, because it makes the documented test work for every classifier pipeline
(CatBoost and scikit-learn alike) by the loss TMLE already uses for bounded outcomes, and falls
back to A's refusal only where no correct fit exists.

## Tests (targeted)

1. Exact: the adapter's fitted `LogisticRegression(penalty=None)` coefficients equal those of a
   direct quasi-binomial GLM fit of `y*` (statsmodels or `cleverly.learners.GLM(family=
   "binomial")` on fractional targets) to `1e-6`; mutation control: stacking with unit weights
   moves them.
2. The F1 repro runs for `LogisticRegression` and `HistGradientBoostingClassifier`, in-sample and
   cross-fitted, and `planned_refits` counts the stacked fits; a classifier without
   `sample_weight` refuses before any refit with the same refusal from `planned_refits`.
3. A nonzero witness: a confounded control (shares an unmeasured cause with A) gives `|z| > 4` and
   a valid control `|z| < 3` at n = 2,000 with `LogisticRegression` (seeded, as the existing
   negative-control witnesses do).
4. Run `test_refutation_reference.py`, `test_refuter_input_reuse.py`, `test_planned_refits.py`,
   `test_longitudinal_negative_controls.py` (unchanged path).

## Docs

TR "Negative controls" sentence on classifier fits (point and longitudinal cases stated
separately); the `_control_estimator` docstring; the UG "Test a control outcome" paragraph gains
one sentence. `python -m tests.docs_impact` decides the rest.

## Studies

The point negative-control rows registered GLM pipelines with a control of the outcome's family,
so their cells never reach this path; no study reruns.
