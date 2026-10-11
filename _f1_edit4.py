from pathlib import Path

p = Path("src/cleverly/interventions/base.py")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, old[:90]
    s = s.replace(old, new)


rep(
    '''    "Stochastic needs a declaration of what density_fn is. Pass density_kind='known' "
    "when g*(a | W) is a fixed function of the covariates, chosen independently of the "
    "analysis sample. A sample-derived''',
    '''    "Stochastic needs a declaration of what density_fn is. Pass density_kind='known' "
    "when g*(a | W), or q_t(a | H_t) at a longitudinal node, is a fixed function of the "
    "covariates or of the node history, chosen independently of the "
    "analysis sample. A sample-derived''',
)
rep(
    '''    "term. Otherwise pass density_fn= as a fixed function of the covariates with "
    "density_kind='known'."
)''',
    '''    "term. Otherwise pass density_fn= as a fixed function of the covariates with "
    "density_kind='known'. A tilt of the mechanism at each node of a longitudinal fit is not "
    "fitted yet; docs/roadmap.md X19 tracks it."
)''',
)
rep(
    '''    ``density_fn`` is handed the covariate frame and returns an ``(n, K)`` array whose
    columns are in :attr:`~cleverly.data.CausalData.arm_codes` order and whose rows sum
    to one.
''',
    '''    ``density_fn`` is handed the covariate frame and returns an ``(n, K)`` array whose
    columns are in :attr:`~cleverly.data.CausalData.arm_codes` order and whose rows sum
    to one.

    The same class is a node of a longitudinal plan, inside a
    :class:`~cleverly.longitudinal.DynamicRegimen`.  There the unit draws its arm at that
    node with probability :math:`q_t(a \\\\mid H_t)`.
''',
)
rep(
    '''    density_fn : callable
        Maps the covariate frame to an ``(n, K)`` array of arm probabilities.
    name : str
        Label used in reported parameter names.
    density_kind : {"known", "estimated"} or None
        The declaration that ``density_fn`` is a known function.  ``"known"`` is the one
        value a fit accepts.''',
    '''    density_fn : callable
        Maps the covariate frame to an ``(n, K)`` array of arm probabilities.  At a
        longitudinal node it is handed the policy frame
        (:meth:`~cleverly.longitudinal.LongitudinalData.policy_frame`): the history
        :math:`[W, L_1, \\\\ldots, L_t]` and the earlier treatments, as labels.  It returns
        an ``(n, K_t)`` array whose columns follow ``treatment_levels[t - 1]``, or a
        dataframe whose columns are exactly those levels.
    name : str
        Label used in reported parameter names.  At a longitudinal node the settings
        report prints it as ``q:name``.
    density_kind : {"known", "estimated"} or None
        The declaration that ``density_fn`` is a known function of the covariates, or at a
        longitudinal node of the node history.  ``"known"`` is the one value a fit
        accepts.''',
)
p.write_text(s, encoding="utf-8", newline="\n")
