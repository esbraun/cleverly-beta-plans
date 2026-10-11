from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str, count: int = 1) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (rel, old[:70], s.count(old))
    p.write_bytes(s.replace(old, new).encode("utf-8"))


I = "docs/technical-reference/inference.md"
edit(
    I,
    """A fit has one status. `TMLEResult.inference_status` and `LongitudinalResult.inference_status`
return it. The estimator decides the status from its configuration and the prepared data. It reads
no fitted quantity. When more than one non-inferential status applies, the fit takes the first one
in the table above. The rows are in that order.""",
    """A fit has one fit status. `TMLEResult.inference_status` and `LongitudinalResult.inference_status`
return it. The estimator decides the fit status from its configuration and the prepared data. It
reads no fitted quantity. When more than one non-inferential status applies, the fit takes the
first one in the table above. The rows are in that order.

A parameter status can sit beside the fit status on some estimates. `"constant_node_plugin"` is
the one parameter status. `LTMLE` stamps it on a parameter whose recursion read a constant node
regression, which is a fitted quantity, and the other estimates keep the fit status. So read each
estimate's `supplies_inference` before its `std_error`, `ci` or `pvalue`. The result's
`inference_status` stays the fit status unless every estimate carries the parameter status.""",
)
edit(
    I,
    """Two selections that mix the statuses raise `ValueError`. No fit produces either input, because the
estimator stamps one status on every estimate it reports.

| function | selection | reason |
| --- | --- | --- |
| `contrast()`, and `smooth_contrast` in `cleverly.inference.results` | estimates that declare different statuses | an inferential status would give the refused input an interval |
| `median_estimates` in `cleverly.inference.influence` | repeats whose estimates declare different statuses | the median would report one draw's refusal under the other draw's name |""",
    """A selection that mixes statuses either takes the parameter status or raises `ValueError`.

| function | selection | result |
| --- | --- | --- |
| `contrast()`, `ratio()`, `rmst()`, `rmtl()`, and `smooth_contrast` in `cleverly.inference.results` | a fit status and the parameter status, such as an inferential risk and a constant-node risk | the derived estimate takes `"constant_node_plugin"`, the earlier status in the table. It reports no interval |
| the same functions | two different fit statuses | `ValueError`. An inferential status would give the refused input an interval. No fit produces this input, because the estimator stamps one fit status on every estimate |
| `median_estimates` in `cleverly.inference.influence` | repeats whose estimates declare different statuses, of any kind | `ValueError`. The median would report one draw's refusal under the other draw's name |""",
)

E = "src/cleverly/longitudinal/estimator.py"
edit(
    E,
    """        Estimates keyed by stable parameter alias. Each declares the fit's one inference
        status, which :attr:`inference_status` returns.""",
    """        Estimates keyed by stable parameter alias. Each declares the fit status, which
        :attr:`inference_status` returns, or a parameter status such as
        ``"constant_node_plugin"``.""",
)
edit(
    E,
    """        ``excess`` can be read against it rather than eyeballed.  On a fit whose status
        supplies no inference the column is ``plugin_std_err``, a diagnostic, as
        :meth:`to_frame` names the same spread.""",
    """        ``excess`` can be read against it rather than eyeballed.  On a fit whose status
        supplies no inference the column is ``plugin_std_err``, a diagnostic, as
        :meth:`to_frame` names the same spread.  Each total takes the status of the
        incidences it sums.  On a fit that supplies inference, a total that reads a
        constant-node incidence has NaN under ``std_err``, its spread under
        ``plugin_std_err``, and its status in an ``inference`` column.""",
)
edit(
    E,
    """            ``inference``
                The inference status, on a fit whose status supplies no inference only.
            ``psi``, ``std_err``, ``ci_lower``, ``ci_upper``
                The estimate, its standard error, and its confidence interval, under
                the requested view.  On a fit whose status supplies no inference the
                three spread columns are ``plugin_std_err``, ``plugin_interval_lower``
                and ``plugin_interval_upper``, a diagnostic, as :meth:`to_frame` names
                them.""",
    """            ``inference``
                The inference status of each row, on a fit whose status supplies no
                inference, or on a fit with a parameter that carries its own status.
            ``psi``, ``std_err``, ``ci_lower``, ``ci_upper``
                The estimate, its standard error, and its confidence interval, under
                the requested view.  On a fit whose status supplies no inference the
                three spread columns are ``plugin_std_err``, ``plugin_interval_lower``
                and ``plugin_interval_upper``, a diagnostic, as :meth:`to_frame` names
                them.  On a fit that supplies inference, a row with a parameter status
                has NaN in the three inferential columns and its diagnostic in the three
                plug-in columns, which the frame then adds.""",
)
edit(
    E,
    '''    """The one inference status of every estimate a longitudinal fit reports.
''',
    '''    """The fit status that every estimate of a longitudinal fit starts from.

    :func:`_parameter_status` may replace it on a parameter whose recursion read a constant
    node regression; every other estimate keeps it.
''',
)
R = "src/cleverly/inference/results.py"
edit(
    R,
    """    Raises
    ------
    ValueError
        When the estimates declare different statuses.
    \"\"\"
    if not estimates:""",
    """    Raises
    ------
    ValueError
        When the estimates declare two different fit statuses. A parameter status beside
        the fit status does not raise.
    \"\"\"
    if not estimates:""",
)
A = "docs/architecture-invariants.md"
edit(
    A,
    """| `smooth_contrast` and `median_estimates` | the status of their inputs, through `inference_status`. A mix of two fit statuses raises `ValueError`. A mix of a fit status and a parameter status takes the earlier one in `NON_INFERENTIAL` |""",
    """| `smooth_contrast` | the status of its inputs, through `inference_status`. A mix of two fit statuses raises `ValueError`. A mix of a fit status and a parameter status takes the earlier one in `NON_INFERENTIAL` |
| `median_estimates` | the status of its repeats. Any mix raises `ValueError`, a parameter status included, because a median would report one draw's refusal under another draw's name |""",
)
L = "docs/technical-reference/longitudinal-tmle.md"
edit(
    L,
    """| the fit | one `DataWarning` that names every such parameter |
| `summary()` | the estimate and a starred plug-in spread, with "not reported" for the interval and the p-value, and the reason under the table |
| `curve()` and `to_frame()` | the status in the `inference` column, and no interval |
| a contrast, `rmst()` and `rmtl()` | the status, when they read such a parameter |
| the simultaneous band | the other parameters only |""",
    """| the fit | one `DataWarning` with the count of such parameters, the first 10 names, and the reason. `constant_node_parameters(result)` lists them all |
| `summary()` | the estimate and a starred plug-in spread, with "not reported" for the interval and the p-value, and the reason under the table |
| `curve()` and `to_frame()` | the status in the `inference` column, NaN in the inferential spread columns, and the plug-in spread in the `plugin_` columns |
| `incidence_total()` | each total takes the status of the incidences it sums, with the same columns as `curve()` |
| a contrast, `rmst()` and `rmtl()` | the status, when they read such a parameter |
| the simultaneous band | the other parameters only. A `CausalStudy` band narrowed to `RegimeMean` or `RegimeContrast` leaves them out too |
| `assess()` | the nuisance item adds the status note, with the count of such parameters |""",
)
