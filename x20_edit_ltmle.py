from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/src/cleverly/longitudinal/estimator.py")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str, count: int = 1) -> None:
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)


sub(
    '''    "n_bootstrap": (
        "the full-refit bootstrap resamples rows and refits, which needs a subset() on the "
        "longitudinal container and a re-run of the whole backward recursion per replicate"
    ),
''',
    "",
)
sub(
    "from ..inference.bootstrap import BootstrapResult\n",
    "from ..inference.bootstrap import BootstrapResult, Resampling, run_bootstrap\n",
)
sub(
    """from ..inference.results import (
    RatioKind,""",
    """from ..inference.results import (
    RatioKind,
    attach_bootstrap,""",
)
sub(
    '''#: Why a fit with two or more causes has no survival view.''',
    '''#: Whether a registered study licenses the longitudinal full-refit bootstrap's percentile
#: interval as inference.  Read by :meth:`LTMLE.fit` into every
#: :class:`~cleverly.inference.BootstrapSummary` it attaches.  The registered study
#: ``full-refit-bootstrap-and-derived-contrasts`` measures it; its evidence page states
#: the scope.
LONGITUDINAL_BOOTSTRAP_INFERENTIAL = True

#: Why a fit with two or more causes has no survival view.''',
)

# Docstring of LTMLE: the two keywords and the contract.
sub(
    '''    run_id : str or None
        An identifier of your own, recorded on :attr:`LongitudinalResult.provenance`.
    n_jobs : int
        Worker count for the parallel fan-out of the recursion.
    **refused : Any
        A point-treatment keyword.  Each one raises :class:`TypeError` with the reason
        that a longitudinal fit does not support it.
    """''',
    '''    run_id : str or None
        An identifier of your own, recorded on :attr:`LongitudinalResult.provenance`.
    n_jobs : int
        Worker count for the parallel fan-out of the recursion.  With ``n_bootstrap > 0``
        the replicates run in parallel and each replicate fit runs with one worker, so
        there is one parallel layer.
    n_bootstrap : int
        Full-refit bootstrap replicates, ``0`` for none.  Otherwise at least 2.  Each
        replicate resamples whole rows of the wide table, or whole clusters, and refits
        everything: the outer split, the treatment and censoring mechanisms, every
        backward regression and fluctuation, and the working-model projection.  A failed
        replicate is dropped and counted, never redrawn.  The bootstrap stream is spawned
        from ``random_state`` and draws nothing the fit itself uses, so the fit's own
        numbers do not move.  A truncation-curve replay does not rerun it.  The registered
        study measures the percentile interval with correctly specified GLM nuisances at
        ``n = 1000`` only.
    bootstrap_resampling : {"auto", "iid", "cluster"}
        ``"auto"`` resamples clusters when ``id=`` is declared, and rows otherwise.
    **refused : Any
        A point-treatment keyword.  Each one raises :class:`TypeError` with the reason
        that a longitudinal fit does not support it.
    """''',
)
sub(
    '''        run_id: str | None = None,
        n_jobs: int = 1,
        **refused: Any,
    ) -> None:
        _validate_learner(outcome_learner, "outcome_learner")''',
    '''        run_id: str | None = None,
        n_jobs: int = 1,
        n_bootstrap: int = 0,
        bootstrap_resampling: Resampling = "auto",
        **refused: Any,
    ) -> None:
        _validate_learner(outcome_learner, "outcome_learner")''',
)
sub(
    '''        self.n_jobs = n_jobs
        refuse_unsupported(refused)
        self._validate_settings()''',
    '''        self.n_jobs = n_jobs
        self.n_bootstrap = n_bootstrap
        self.bootstrap_resampling = bootstrap_resampling
        refuse_unsupported(refused)
        self._validate_settings()''',
)
sub(
    '''        if self.n_folds < 1:
            raise ValueError(f"n_folds must be at least 1; got {self.n_folds}")
        if self.max_iter < 1:''',
    '''        if self.n_folds < 1:
            raise ValueError(f"n_folds must be at least 1; got {self.n_folds}")
        if self.n_bootstrap and self.n_bootstrap < 2:
            raise ValueError(f"n_bootstrap must be 0 or at least 2; got {self.n_bootstrap}")
        if self.bootstrap_resampling not in ("auto", "iid", "cluster"):
            raise ValueError("resampling must be 'auto', 'iid', or 'cluster'")
        if self.max_iter < 1:''',
)
# Pre-fit cluster check and the bootstrap after the result.
sub(
    '''        self._refuse_cross_fitted_design(prepared)
        folds = self._folds(prepared)''',
    '''        self._refuse_cross_fitted_design(prepared)
        if (
            self.n_bootstrap
            and self.bootstrap_resampling == "cluster"
            and prepared.cluster is None
        ):
            # The refusal ``run_bootstrap`` would raise after the fit, raised before any
            # learner.
            raise ValueError("resampling='cluster' requires the data to carry cluster ids")
        folds = self._folds(prepared)''',
)
sub(
    '''        return LongitudinalResult(
            estimates=estimates,
            fits=fits,
            data=prepared,
            config=config,
            scaler=scaler,
            mechanism=mechanism,
            folds=folds,
            provenance=self._provenance(prepared, folds),
            simultaneous=bands,
            parameter_index=reported.index,
            msm=model,
            msm_fits=msm_fits,
            replay_recipe=replay_recipe,
        )
''',
    '''        result = LongitudinalResult(
            estimates=estimates,
            fits=fits,
            data=prepared,
            config=config,
            scaler=scaler,
            mechanism=mechanism,
            folds=folds,
            provenance=self._provenance(prepared, folds),
            simultaneous=bands,
            parameter_index=reported.index,
            msm=model,
            msm_fits=msm_fits,
            replay_recipe=replay_recipe,
        )
        if self.n_bootstrap:
            # Spawned from ``random_state`` inside ``run_bootstrap``, so the stream draws
            # nothing the fit above used: its split and its multiplier band are unchanged.
            bootstrap = run_bootstrap(
                prepared,
                self._bootstrap_estimates,
                n_replicates=self.n_bootstrap,
                resampling=self.bootstrap_resampling,
                random_state=self.random_state,
                n_jobs=self.n_jobs,
            )
            result = attach_bootstrap(
                result, bootstrap, inferential=LONGITUDINAL_BOOTSTRAP_INFERENTIAL
            )
        return result

    def _replicate_estimator(self) -> LTMLE:
        """This estimator's settings for one bootstrap replicate.

        The same regimens, reference, horizons, working model, bounds and learner
        specifications, with no bootstrap, no simultaneous band and one worker.  Every
        learner is resolved and cloned again inside :meth:`fit`, so a replicate refits
        everything.
        """
        replicate = copy.copy(self)
        replicate.n_bootstrap = 0
        replicate.simultaneous = False
        replicate.n_jobs = 1
        return replicate

    def _bootstrap_estimates(self, data: LongitudinalData) -> dict[str, float]:
        """One bootstrap replicate: a full refit on the resample, point estimates only.

        Runs the same path as :meth:`fit`, not :func:`_refit_bound`, which holds the
        mechanism and the folds fixed.

        Parameters
        ----------
        data : LongitudinalData
            The resampled container.

        Returns
        -------
        dict of str to float
            The point estimate of every reported parameter.
        """
        refit = self._replicate_estimator().fit(data)
        return {name: estimate.psi for name, estimate in refit.estimates.items()}
''',
)
sub("import warnings\nfrom collections.abc", "import copy\nimport warnings\nfrom collections.abc")
# Truncation curve note.
sub(
    '''    Notes
    -----
    It runs :func:`~cleverly.longitudinal.regimen.refuse_regimen_rules` on
    ``result.config.regimens`` first.''',
    '''    Notes
    -----
    A replay does not rerun the full-refit bootstrap.  The curve reports point estimates
    only, and the replay comparison at the fitted bound ignores the bootstrap summaries.

    It runs :func:`~cleverly.longitudinal.regimen.refuse_regimen_rules` on
    ``result.config.regimens`` first.''',
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
