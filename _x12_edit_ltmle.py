from pathlib import Path

p = Path("src/cleverly/longitudinal/estimator.py")
t = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global t
    assert t.count(old) >= 1, old[:100]
    t = t.replace(old, new, count)


sub(
    '''        n_bootstrap: int = 0,
        bootstrap_resampling: Resampling = "auto",
        **refused: Any,
    ) -> None:
        _validate_learner(outcome_learner, "outcome_learner")''',
    '''        n_bootstrap: int = 0,
        bootstrap_resampling: Resampling = "auto",
        density_bins: int = 20,
        ratio: str = "density",
        **refused: Any,
    ) -> None:
        _validate_learner(outcome_learner, "outcome_learner")''',
)
sub(
    '''        self.bootstrap_resampling = bootstrap_resampling
        refuse_unsupported(refused)
        self._validate_settings()''',
    '''        self.bootstrap_resampling = bootstrap_resampling
        self.density_bins = density_bins
        self.ratio = ratio
        refuse_unsupported(refused)
        self._validate_settings()''',
)
sub(
    '''        if self.max_iter < 1:
            raise ValueError(f"max_iter must be at least 1; got {self.max_iter}")''',
    '''        if self.max_iter < 1:
            raise ValueError(f"max_iter must be at least 1; got {self.max_iter}")
        if self.ratio not in ("density", "classifier"):
            raise ValueError(
                f"ratio must be 'density' or 'classifier'; got {self.ratio!r}. It is how a "
                "continuous node's policy ratio is estimated: a binned conditional density, or "
                "a stacked classification (Diaz et al. 2023, Section 5.4)"
            )
        if self.density_bins < 3:
            raise ValueError(f"density_bins must be at least 3; got {self.density_bins}")''',
)
sub(
    '''        weights_estimated: bool = False,
        family: str = "auto",
        **refused: Any,
    ) -> LongitudinalResult:''',
    '''        weights_estimated: bool = False,
        family: str = "auto",
        continuous_treatment: Sequence[str] = (),
        **refused: Any,
    ) -> LongitudinalResult:''',
)
sub(
    '''        family : {"auto", "binomial", "gaussian"}
            The outcome family.  ``"auto"`` infers it from the outcome.
        **refused : Any
            A point-treatment keyword.  Each one raises :class:`TypeError` with the
            reason that a longitudinal fit does not support it.

        Returns
        -------
        LongitudinalResult''',
    '''        family : {"auto", "binomial", "gaussian"}
            The outcome family.  ``"auto"`` infers it from the outcome.
        continuous_treatment : sequence of str
            The treatment columns that hold a continuous dose, as for
            :meth:`LongitudinalData.from_frame`.  Each such node takes a modified treatment
            policy.
        **refused : Any
            A point-treatment keyword.  Each one raises :class:`TypeError` with the
            reason that a longitudinal fit does not support it.

        Returns
        -------
        LongitudinalResult''',
)
sub(
    '''            weights_estimated=weights_estimated,
            family=family,
        )
        regimens = resolve_regimens(self.regimens, prepared.n_times)''',
    '''            weights_estimated=weights_estimated,
            family=family,
            continuous_treatment=continuous_treatment,
        )
        regimens = resolve_regimens(self.regimens, prepared.n_times)''',
)
sub(
    '''        weights_type: str,
        weights_estimated: bool,
        family: str,
    ) -> LongitudinalData:
        if isinstance(data, LongitudinalData):''',
    '''        weights_type: str,
        weights_estimated: bool,
        family: str,
        continuous_treatment: Sequence[str] = (),
    ) -> LongitudinalData:
        if isinstance(data, LongitudinalData):''',
)
sub(
    '''            if weights_estimated:
                named.append("weights_estimated")
            if named:''',
    '''            if weights_estimated:
                named.append("weights_estimated")
            if continuous_treatment:
                named.append("continuous_treatment")
            if named:''',
)
sub(
    '''            weights_estimated=weights_estimated,
            family=family,
        )

    def''',
    '''            weights_estimated=weights_estimated,
            family=family,
            continuous_treatment=continuous_treatment,
        )

    def''',
)
sub(
    '''            folds=folds,
            n_jobs=self.n_jobs,
        )

        # One projection per cause''',
    '''            folds=folds,
            n_jobs=self.n_jobs,
            density_bins=self.density_bins,
            ratio=self.ratio,
        )
        # A modified treatment policy's ratio numerator reads the fitted mechanism, so it is
        # attached to its plan here, once, from the out-of-fold fit.
        plans = attach_policy_numerators(plans, mechanism.policy_numerators)

        # One projection per cause''',
)
sub(
    '''    resolve_plans,''',
    '''    attach_policy_numerators,
    resolve_plans,''',
)
p.write_text(t, encoding="utf-8")
print("ok")
