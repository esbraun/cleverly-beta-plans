from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/src/cleverly")
p = root / "estimators/tmle.py"
s = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)


sub('''from ..data.causal_data import CausalData, TreatmentKind, arm_share
''', '''from ..data.causal_data import CausalData, TreatmentKind, arm_share
from ..data.known_mechanism import (
    KNOWN_CTMLE_REFUSAL,
    KNOWN_POLICIES_REFUSAL,
    KNOWN_SCREEN_REFUSAL,
    moved_known_values_refusal,
)
''')
sub('''from ._nuisance import NuisanceEstimates, RepeatFit, fit_nuisances''',
    '''from ._nuisance import KnownPropensity, NuisanceEstimates, RepeatFit, fit_nuisances''')

# --- class docstring: learners, g_bounds, screen_treatment
sub('''        Scikit-learn-compatible nuisance estimators for ``Qbar(A, W)`` and ``g(W)``.
        When omitted, each task receives the concrete default
        :class:`~cleverly.learners.SuperLearner`.''', '''        Scikit-learn-compatible nuisance estimators for ``Qbar(A, W)`` and ``g(W)``.
        When omitted, each task receives the concrete default
        :class:`~cleverly.learners.SuperLearner`.  Data that declares a known treatment
        mechanism (``treatment_probabilities=`` in :meth:`fit`) fits no treatment learner.''')
sub('''    g_bounds:
        Propensity truncation.  ``"auto"`` uses ``5 / (sqrt(n) log n)`` for the
        ATE family and ``0.025`` for the ATT/ATC, matching R's ``tmle``.''', '''    g_bounds:
        Propensity truncation.  ``"auto"`` uses ``5 / (sqrt(n) log n)`` for the
        ATE family, as R's ``tmle`` 2.1.1 does, and ``0.025`` for the ATT/ATC.  The
        pinned ``tmle`` 2.1.1 uses the sample-size rule for the ATT/ATC as well, so the
        ATT/ATC value is this package's choice.  A fit on data that declares a known
        treatment mechanism refuses a bound pair that would move a known value, before any
        learner.''')
sub('''    screen_treatment, screen_threshold, min_retain:
        Pre-screen covariates for the treatment model (R's ``prescreenW.g``).''', '''    screen_treatment, screen_threshold, min_retain:
        Pre-screen covariates for the treatment model (R's ``prescreenW.g``).  Refused
        beside a declared known mechanism, which replaces the treatment model.''')

# --- fit signature and docs
sub('''        treatment_kind: TreatmentKind | None = None,
        treatment_delta: str | None = None,
    ) -> TMLEResultSet:
        """Fit the estimator.''', '''        treatment_kind: TreatmentKind | None = None,
        treatment_delta: str | None = None,
        treatment_probabilities: Any = None,
    ) -> TMLEResultSet:
        """Fit the estimator.''')
sub('''            construction of :mod:`cleverly.estimators.composite` for the arm means and
            their contrasts, in sample.  See :meth:`~cleverly.data.CausalData.from_frame`.

        Returns''', '''            construction of :mod:`cleverly.estimators.composite` for the arm means and
            their contrasts, in sample.  See :meth:`~cleverly.data.CausalData.from_frame`.
        treatment_probabilities:
            The known treatment mechanism ``P(A = a | W)`` of a randomized design.  The fit
            then divides by it in place of an estimate and fits no treatment learner.  The
            preferred form maps each level to the frame column that holds its probability,
            ``{"active": "p_active", "placebo": "p_placebo"}``; the array forms of
            :meth:`~cleverly.data.CausalData.from_frame` are read too.  With a known
            mechanism the estimator is consistent for any outcome learner and its interval is
            exact rather than conservative (Moore and van der Laan 2009).  The declaration is
            carried on the data, so a bootstrap replicate reads the known values of its own
            rows.  Beside a prepared :class:`~cleverly.data.CausalData` the array forms are
            attached with :meth:`~cleverly.data.CausalData.with_known_mechanism`, and a
            container that already declares one refuses a second.

        Returns''')
sub('''            treatment_kind=treatment_kind,
            treatment_delta=treatment_delta,
        )
        if not prepared.has_intermediate:''', '''            treatment_kind=treatment_kind,
            treatment_delta=treatment_delta,
            treatment_probabilities=treatment_probabilities,
        )
        if not prepared.has_intermediate:''')

# --- _prepare
sub('''        treatment_kind: TreatmentKind | None = None,
        treatment_delta: str | None = None,
    ) -> CausalData:
        """Coerce whatever the caller passed into a validated :class:`CausalData`."""''', '''        treatment_kind: TreatmentKind | None = None,
        treatment_delta: str | None = None,
        treatment_probabilities: Any = None,
    ) -> CausalData:
        """Coerce whatever the caller passed into a validated :class:`CausalData`."""''')
sub('''                raise ValueError(
                    "column names cannot be combined with a CausalData input; the roles are "
                    "already assigned"
                )
            return data''', '''                raise ValueError(
                    "column names cannot be combined with a CausalData input; the roles are "
                    "already assigned"
                )
            if treatment_probabilities is not None:
                return data.with_known_mechanism(treatment_probabilities)
            return data''')
sub('''                _default_treatment_kind(self.policies) if treatment_kind is None else treatment_kind
            ),
            treatment_delta=treatment_delta,
        )''', '''                _default_treatment_kind(self.policies) if treatment_kind is None else treatment_kind
            ),
            treatment_delta=treatment_delta,
            treatment_probabilities=treatment_probabilities,
        )''')

# --- preflight
sub('''        ``par`` and ``paf`` beside ``delta=``.
        """
        if data.has_missing_treatment:''', '''        ``par`` and ``paf`` beside ``delta=``.

        Data that declares a known treatment mechanism meets
        :meth:`_refuse_known_compositions` first, and the bound check of
        :meth:`_refuse_moved_known_values` once the targets are resolved.
        """
        self._refuse_known_compositions(data)
        if data.has_missing_treatment:''')
sub('''        self._scaler(data)
        resolve_g_bounds(self.g_bounds, self._bounds_n(data), for_att=False)
        resolve_g_bounds(self.g_bounds, self._bounds_n(data), for_att=True)
        self._reference_arm(data)
        return estimands''', '''        self._scaler(data)
        resolve_g_bounds(self.g_bounds, self._bounds_n(data), for_att=False)
        resolve_g_bounds(self.g_bounds, self._bounds_n(data), for_att=True)
        self._refuse_moved_known_values(data, estimands)
        self._reference_arm(data)
        return estimands

    def _refuse_known_compositions(self, data: CausalData) -> None:
        """Refuse a composition that a declared known mechanism does not support.

        Each refusal reads the configuration and the data, before any learner.  A declared
        missing treatment is refused by
        :func:`~cleverly.estimators.composite.missing_treatment_refusal`, which the
        preflight asks next, so that one gate keeps every missing-treatment sentence.

        Parameters
        ----------
        data : CausalData
            The prepared data.

        Raises
        ------
        CapabilityError
            For ``CTMLE`` and for ``policies=``.
        ValueError
            For ``screen_treatment=True``, which conflicts with the declaration.
        """
        if data.known_treatment is None:
            return
        if self._assessment_method == "collaborative_tmle":
            raise CapabilityError(KNOWN_CTMLE_REFUSAL)
        if self.policies:
            raise CapabilityError(KNOWN_POLICIES_REFUSAL)
        if self.screen_treatment:
            raise ValueError(KNOWN_SCREEN_REFUSAL)

    def _refuse_moved_known_values(self, data: CausalData, estimands: Sequence[str]) -> None:
        """Refuse a bound pair that would move a declared known treatment probability.

        Truncating a known design mechanism moves the estimate with no variance reason, so
        the fit checks every bound pair it uses: the ATE-family pair, and the ATT/ATC pair
        when ``att`` or ``atc`` is requested.  An incremental target reads the mechanism
        untruncated, and the natural-course mean reads none, so neither adds a pair.  The
        rule that decides which values move is :meth:`Propensity.truncate
        <cleverly.estimators._nuisance.Propensity.truncate>`, the one the targeting step
        applies.

        Parameters
        ----------
        data : CausalData
            The prepared data.
        estimands : sequence of str
            The resolved targets.

        Raises
        ------
        CapabilityError
            If a bound pair would move a known value.
        """
        known = data.known_treatment
        if known is None:
            return
        mean = resolve_g_bounds(self.g_bounds, self._bounds_n(data), for_att=False)
        conditional = resolve_g_bounds(self.g_bounds, self._bounds_n(data), for_att=True)
        pairs: list[tuple[float, float]] = []
        for group in self._groups(estimands):
            if group in ("ipsi", "natural_course"):
                continue
            pair = g_bounds_for(group, mean, conditional)
            if pair not in pairs:
                pairs.append(pair)
        mechanism = KnownPropensity(np.asarray(known.values, dtype=float), data.arm_codes)
        for pair in pairs:
            moved = mechanism.truncate(pair).units
            if np.any(moved):
                raise CapabilityError(
                    moved_known_values_refusal(int(np.count_nonzero(moved)), pair, known.values)
                )''')

# --- config
sub('''            fits_treatment=not _is_natural_course(data, estimands),
            continuous_treatment=data.is_continuous_treatment,''', '''            fits_treatment=not _is_natural_course(data, estimands),
            treatment_mechanism=(
                "known"
                if data.known_treatment is not None and not _is_natural_course(data, estimands)
                else "estimated"
            ),
            continuous_treatment=data.is_continuous_treatment,''')

# --- positivity wording
sub('''        if nuisance.fits_treatment:
            outside = nuisance.propensity.truncate(config.g_bounds).fraction
            if outside > _TRUNCATION_WARN_FRACTION:
                warnings.warn(
                    f"{outside:.1%} of units have an estimated treatment probability outside the "''',
    '''        if nuisance.fits_treatment:
            outside = nuisance.propensity.truncate(config.g_bounds).fraction
            kind = "a known" if nuisance.treatment_mechanism == "known" else "an estimated"
            if outside > _TRUNCATION_WARN_FRACTION:
                warnings.warn(
                    f"{outside:.1%} of units have {kind} treatment probability outside the "''')

# --- retarget: known tilt has no mechanism equation
sub('''            targeted = nuisance
            targeting_submodel: Submodel | None = None
            if needs_mechanism(group):''', '''            targeted = nuisance
            targeting_submodel: Submodel | None = None
            # A tilt of a declared known mechanism is a known stochastic regime: there is no
            # mechanism equation to solve, so it takes the ordinary branch below.
            known_tilt = nuisance.incremental is not None and nuisance.incremental.mechanism_known
            if needs_mechanism(group) and not known_tilt:''')

# --- functional entry point
sub('''    covariate_names: Sequence[str] | None = None,
    **kwargs: Any,
) -> TMLEResultSet:
    """Array-oriented entry point, mirroring ``tmle(Y, A, W, ...)`` in R.

    A thin wrapper over :class:`TMLE`; the argument names follow R's ``tmle`` package
    so existing analysis scripts translate directly.  Every keyword accepted by
    :class:`TMLE` may be passed through.  ``DeltaA`` is the treatment observation
    indicator in R ``drtmle``'s spelling, beside ``Delta`` for the outcome.''', '''    covariate_names: Sequence[str] | None = None,
    g1W: Any = None,
    **kwargs: Any,
) -> TMLEResultSet:
    """Array-oriented entry point, mirroring ``tmle(Y, A, W, ...)`` in R.

    A thin wrapper over :class:`TMLE`; the argument names follow R's ``tmle`` package
    so existing analysis scripts translate directly.  Every keyword accepted by
    :class:`TMLE` may be passed through.  ``DeltaA`` is the treatment observation
    indicator in R ``drtmle``'s spelling, beside ``Delta`` for the outcome.  ``g1W`` is
    R's known ``P(A = 1 | W)``, read as the ``(n,)`` form of ``treatment_probabilities=``
    at two arms; it replaces the treatment learner.''')
sub('''        family=kwargs.get("family", "auto"),
        treatment_delta=DeltaA,
    )
    estimator = TMLE(**kwargs)''', '''        family=kwargs.get("family", "auto"),
        treatment_delta=DeltaA,
        treatment_probabilities=g1W,
    )
    estimator = TMLE(**kwargs)''')
p.write_text(s, encoding="utf-8", newline="\n")

p = root / "estimators/base.py"
s = p.read_text(encoding="utf-8")
sub('''    fits_treatment: bool = True
    #: Whether the treatment is a continuous dose''', '''    fits_treatment: bool = True
    #: ``"known"`` when the fit divided by a mechanism the data declares known
    #: (:attr:`~cleverly.data.CausalData.known_treatment`), else ``"estimated"``.  Recorded
    #: so a result read back from disk says which one its interval rests on.
    treatment_mechanism: str = "estimated"
    #: Whether the treatment is a continuous dose''')
sub('''            lines.append(bounds)
        if self.bounded_mechanisms:''', '''            lines.append(bounds)
        if self.treatment_mechanism == "known":
            lines.append(
                "treatment mechanism: known (declared); no truncation bound moved a known value"
            )
        if self.bounded_mechanisms:''')
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
