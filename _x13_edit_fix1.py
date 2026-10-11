from pathlib import Path

p = Path("src/cleverly/estimators/_nuisance.py")
s = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)


sub('''    n_jobs: int = 1,
    remedy: str = _CROSS_FIT_REMEDY,
) -> tuple[dict[str, FloatArray], list[SuperLearnerDiagnostics]]:
    """Out-of-fold predictions of one nuisance regression.
''', '''    n_jobs: int = 1,
    remedy: str = _CROSS_FIT_REMEDY,
    constant_folds: list[int] | None = None,
) -> tuple[dict[str, FloatArray], list[SuperLearnerDiagnostics]]:
    """Out-of-fold predictions of one nuisance regression.
''')
sub('''    remedy:
        The sentences a fold with no trainable rows closes its error with.

    Returns
    -------
    Predictions per named design, and the Super Learner diagnostics per fold (empty
    when the learner is not a Super Learner).
    """''', '''    remedy:
        The sentences a fold with no trainable rows closes its error with.
    constant_folds:
        A list that collects the training folds whose positive-weight rows hold one target
        value.  ``None`` fits the learner on every fold.  With a list, such a fold fits no
        learner and predicts that value, which is the maximum-likelihood fit of a binary
        target with one observed class.  The one-based index of each such fold is
        appended, and ``0`` stands for the in-sample fit.  Only a binary target with no
        ``classes`` takes it.

    Returns
    -------
    Predictions per named design, and the Super Learner diagnostics per fold (empty
    when the learner is not a Super Learner).
    """''')
sub('''        n_jobs=n_jobs,
        remedy=remedy,
    )
    return predictions, diagnostics
''', '''        n_jobs=n_jobs,
        remedy=remedy,
        constant_folds=constant_folds,
    )
    return predictions, diagnostics
''')
sub('''    n_jobs: int = 1,
    remedy: str = _CROSS_FIT_REMEDY,
) -> tuple[dict[str, FloatArray], dict[str, FloatArray], list[SuperLearnerDiagnostics]]:''', '''    n_jobs: int = 1,
    remedy: str = _CROSS_FIT_REMEDY,
    constant_folds: list[int] | None = None,
) -> tuple[dict[str, FloatArray], dict[str, FloatArray], list[SuperLearnerDiagnostics]]:''')
sub('''    n = design.shape[0]
    mask = np.ones(n, dtype=bool) if fit_mask is None else np.asarray(fit_mask, dtype=bool)
    if not mask.any():
        raise ValueError("no rows are eligible for fitting this nuisance model")

    def predict(model: Learner, matrix: FloatArray) -> FloatArray:
        if classes is None:
            return _clip(predict_mean(model, matrix, task), clip)
        return _clip(predict_probabilities(model, matrix, classes), clip)
''', '''    n = design.shape[0]
    mask = np.ones(n, dtype=bool) if fit_mask is None else np.asarray(fit_mask, dtype=bool)
    if not mask.any():
        raise ValueError("no rows are eligible for fitting this nuisance model")
    if constant_folds is not None and (classes is not None or task != "classification"):
        raise ValueError("constant_folds applies to a binary target with no classes only")

    def one_value(rows: IntArray) -> float | None:
        """The single target value of ``rows`` with positive weight, or ``None``."""
        if constant_folds is None:
            return None
        informative = rows[np.asarray(weights, dtype=float)[rows] > 0.0]
        values = np.unique(np.asarray(target, dtype=float)[informative])
        return float(values[0]) if values.size == 1 else None

    def fit(rows: IntArray) -> Learner:
        value = one_value(rows)
        if value is not None:
            return _ConstantFit(value)
        return fit_on_rows(learner, design, target, weights, rows, task, groups)

    def predict(model: Learner, matrix: FloatArray) -> FloatArray:
        if isinstance(model, _ConstantFit):
            return _clip(np.full(matrix.shape[0], model.value, dtype=float), clip)
        if classes is None:
            return _clip(predict_mean(model, matrix, task), clip)
        return _clip(predict_probabilities(model, matrix, classes), clip)
''')
sub('''    if folds.is_single:
        rows = np.flatnonzero(mask)
        model = fit_on_rows(learner, design, target, weights, rows, task, groups)
        predictions = {name: predict(model, matrix) for name, matrix in predict_designs.items()}''', '''    if folds.is_single:
        rows = np.flatnonzero(mask)
        model = fit(rows)
        if constant_folds is not None and isinstance(model, _ConstantFit):
            constant_folds.append(0)
        predictions = {name: predict(model, matrix) for name, matrix in predict_designs.items()}''')
sub('''        model = fit_on_rows(learner, design, target, weights, rows, task, groups)
        predictions = {
            name: predict(model, matrix[test]) for name, matrix in predict_designs.items()
        }''', '''        model = fit(rows)
        predictions = {
            name: predict(model, matrix[test]) for name, matrix in predict_designs.items()
        }''')
sub('''    for fold, test, predictions, companion_values, diagnostics in results:
        for name, values in predictions.items():
            out[name][test] = values''', '''    for fold, test, predictions, companion_values, diagnostics in results:
        # Read from the rows, by the test ``fit`` applies, rather than from the workers'
        # models, which a process pool does not hand back.
        if constant_folds is not None and one_value(jobs[fold][1][mask[jobs[fold][1]]]) is not None:
            constant_folds.append(fold + 1)
        for name, values in predictions.items():
            out[name][test] = values''')
sub('''def _companion_matrix(design: CompanionDesign, fold: int) -> FloatArray:''', '''@dataclass(frozen=True)
class _ConstantFit:
    """A fold's fit of a binary target that took one value on the fold's training rows.

    The maximum-likelihood probability of that value is one, so the fold predicts
    ``value`` everywhere and fits no learner.  A standard classifier refuses such a target,
    and a regularised one returns a value short of it.
    """

    value: float


def _companion_matrix(design: CompanionDesign, fold: int) -> FloatArray:''')
p.write_bytes(s.encode("utf-8"))
