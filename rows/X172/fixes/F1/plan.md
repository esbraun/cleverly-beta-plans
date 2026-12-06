# X172-F1 fix plan: a continuous negative control on a fit with a classifier outcome learner

Finding: [X172-F1](../../../../external-review/library-audit-2026-12-06/findings/X172-F1.md).
Code branch (cleverly-tmle): `claude/x172-f1-f10` from main after the F2 PR, one PR with X172-F10.
Revision 2: plan review 1 (2026-12-06) is folded in; it rejected the soft-label stacking design
(option B of revision 1) as written, and this revision takes its alternative C with A as the
fallback.

## The defect

`_control_estimator` (`validation/refute.py:5208`) keeps the fit's classifier for a continuous
control on a point fit, which has no pseudo-outcome learner. scikit-learn classifiers then raise
`Unknown label type: continuous` inside the control refit, after the other tests' refits, and
`planned_refits` accepts the request. `CatBoostClassifier` does not "accept soft labels": on float
targets it fits `MultiClass` with one class per distinct value (review 1 checked 300 rows, 300
classes), and the library's regression path reads `predict`'s training label as Q. So the
CatBoost path that "runs" today returns a silently wrong control fit, and at 100k rows it is
infeasible.

## Why not stacking (revision 1, option B)

A non-binary outcome's initial Q is fitted with the learner's own loss on the scaled target and
read through `predict` (`_nuisance.py:3136`, `learners/_fitting.py:582`), so the stacking design
rested on a false premise. It also needs a strict weight check (a `fit(**kwargs)` or Super Learner
candidate that drops the weights predicts 0.5 silently), grouped inner CV so a unit's two copies
stay together, and it changes the meaning of row-count hyperparameters and turns on
`HistGradientBoosting`'s early stopping. Each is fixable, but together they make a learner
configuration the user never chose.

## Change

**C. A declared regression learner for the control.** `refute()` and `planned_refits()` gain
`negative_control_learner=` (a scikit-learn-compatible regressor, default `None`), mirroring the
structural fit's `regression_learner=` and the rule that users bring their own learners. When the
control is non-binary and the fit's outcome learner is classification-only (the existing
`_classification_only_learner`, which counts `CatBoostClassifier`, plus a binomial `GLM`), the
control refit uses `negative_control_learner`, cloned per fold, on the control's bounded scale as
any continuous outcome. It is ignored, with a `UserWarning`, when the control is binary or the
outcome learner already regresses. On a longitudinal fit it takes the place of the pseudo-outcome
learner for the control only when given; the current longitudinal swap stays the default there.

**A. Otherwise refuse in preflight.** A new rule in `_refute_preflight` (so `planned_refits`
raises the same record): a non-binary control on a point fit with a classification-only outcome
learner and no `negative_control_learner` refuses with `invalid_declaration`, before any refit,
naming the two remedies (pass `negative_control_learner=`, or a binary control).

Wording: `_control_learner_clause` / `_learner_clause` name "the declared control learner, <name>"
and stop calling the fit's own classifier a pseudo-outcome learner on point fits.

Scope reading: unchanged. The NCO reading uses the primary fit's configuration with the control's
family and event count (`refute.py:6972-6986`), and learners are not a scope axis (X129), so a
gaussian-control row whose other axes match covers this reading. No family marker is copied.

## Tests (targeted)

1. The F1 repro with `LogisticRegression` and `HistGradientBoostingClassifier`, in sample and
   cross-fitted, and with a `CatBoostClassifier` when installed (else a stub classifier that
   treats float labels as classes): without the keyword `refute()` refuses before any refit (a
   counting learner records no fit) and `planned_refits` raises the same refusal; with
   `negative_control_learner=LinearRegression()` it runs.
2. Wiring witness: the control refit's initial Q equals the declared learner's predictions on
   the design (a spy learner records its `fit` targets and `predict` outputs), and the targets
   are the control's scaled values; mutations (the fit's classifier, an unscaled target) fail it.
3. Power and null at n = 2,000, seeded: a control sharing an unmeasured cause with the treatment
   gives `|z| > 4`; a valid control `|z| < 3`.
4. A binary control, or a regression outcome learner, with the keyword set warns and ignores it.
5. Run: the NCO test modules, `test_planned_refits.py`, `test_refuter_input_reuse.py`,
   `test_longitudinal_negative_controls.py`, `test_refute_checkpoint.py -k negative`.

## Docs

TR "Negative controls": the classifier sentence becomes the point and longitudinal cases with the
new keyword; the `refute`/`planned_refits` parameter docs; the UG "Test a control outcome"
paragraph gains one sentence. `python -m tests.docs_impact` decides the rest. New code stays in
`refute.py` (no new module).

## Studies

None. The registered point NCO laws carry controls of the outcome's own family
(`refuter_calibration_point.py:27`), so a classifier fit never meets a continuous control there.
