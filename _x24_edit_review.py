from pathlib import Path


def edit(path: str, pairs: list[tuple[str, str]]) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, s.count(old), old[:90])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


# --- finding 4: fold-evaluated df = min(J - 2, J - V) ------------------------------------
edit(
    "src/cleverly/inference/influence.py",
    [
        (
            """    A builder records which rows an estimate reads, and the stamp turns that record into
    degrees of freedom. An estimate named in :attr:`stratum_of` reads the rows of its
    baseline stratum. Every other estimate reads every row.
""",
            """    A builder records which rows an estimate reads, and the stamp turns that record into
    degrees of freedom. An estimate named in :attr:`stratum_of` reads the rows of its
    baseline stratum. Every other estimate reads every row.

    An estimate named in :attr:`fold_evaluated` carries the fold-evaluated variance of
    :func:`~cleverly.inference.cross_validated_variance`. That variance centres the cluster
    totals inside each of the :attr:`validation_folds` folds, so it estimates one mean per
    fold and has :math:`J - V` degrees of freedom, the pooled within-group count. Below
    :data:`~cleverly._inference_status.FEW_CLUSTER_THRESHOLD` clusters such an estimate takes
    :math:`\\min(J - 2, J - V)`.
""",
        ),
        (
            """    stratum_of : mapping of str to int, default={}
        The stratum code of each stratum estimate, keyed by estimate name.
    \"\"\"

    cluster: IntArray
    weights: FloatArray | None = None
    strata: IntArray | None = None
    stratum_of: Mapping[str, int] = MappingProxyType({})
""",
            """    stratum_of : mapping of str to int, default={}
        The stratum code of each stratum estimate, keyed by estimate name.
    fold_evaluated : frozenset of str, default=frozenset()
        The names whose variance is the fold-evaluated one.
    validation_folds : int, default=0
        The number of validation folds that variance averages over.
    \"\"\"

    cluster: IntArray
    weights: FloatArray | None = None
    strata: IntArray | None = None
    stratum_of: Mapping[str, int] = MappingProxyType({})
    fold_evaluated: frozenset[str] = frozenset()
    validation_folds: int = 0

    def with_fold_evaluated(self, names: Iterable[str], validation_folds: int) -> ClusterReference:
        \"\"\"This record with ``names`` read as fold-evaluated estimates over that many folds.

        Parameters
        ----------
        names : iterable of str
            The names whose variance is the fold-evaluated one.
        validation_folds : int
            The number of validation folds.

        Returns
        -------
        ClusterReference
            A copy that applies :math:`\\min(J - 2, J - V)` to ``names``.
        \"\"\"
        return replace(
            self, fold_evaluated=frozenset(names), validation_folds=int(validation_folds)
        )
""",
        ),
        (
            """        code = self.stratum_of.get(name)
        if code is None:
            return cluster_reference_df(self.cluster, self.weights)
        assert self.strata is not None
        return cluster_reference_df(self.cluster, self.weights, rows=self.strata == code)
""",
            """        code = self.stratum_of.get(name)
        if code is None:
            df = cluster_reference_df(self.cluster, self.weights)
        else:
            assert self.strata is not None
            df = cluster_reference_df(self.cluster, self.weights, rows=self.strata == code)
        if df is None or name not in self.fold_evaluated:
            return df
        # ``df`` is J - 2, so J - V is ``df + 2 - V``. The one-cluster-fold refusal keeps
        # V at most J / 2, so the value stays positive.
        return min(df, df + 2 - self.validation_folds)
""",
        ),
        (
            "from collections.abc import Mapping, Sequence\n",
            "from collections.abc import Iterable, Mapping, Sequence\n",
        ),
    ],
)
edit(
    "src/cleverly/estimators/tmle.py",
    [
        (
            """        ordered = stamp_inference(_in_report_order(estimates, requested), status, cluster_reference)""",
            """        if cluster_reference is not None and self.cv_evaluation and indices:
            # The headline is the fold-evaluated report, whose variance has J - V degrees of
            # freedom (ClusterReference). The stacked report keeps J - 2.
            headline_reference = cluster_reference.with_fold_evaluated(
                fold_evaluated_report, len(indices)
            )
        else:
            headline_reference = cluster_reference
        ordered = stamp_inference(
            _in_report_order(estimates, requested), status, headline_reference
        )""",
        ),
    ],
)
edit(
    "src/cleverly/estimators/base.py",
    [
        (
            """        return replace(
            self,
            pooled=stamp_inference(self.pooled, status, reference),
            fold_evaluated=stamp_inference(self.fold_evaluated, status, reference),
        )""",
            """        fold_reference = (
            None
            if reference is None
            else reference.with_fold_evaluated(self.fold_evaluated, self.n_folds)
        )
        return replace(
            self,
            pooled=stamp_inference(self.pooled, status, reference),
            fold_evaluated=stamp_inference(self.fold_evaluated, status, fold_reference),
        )""",
        ),
        (
            """        reference : ClusterReference or None, default=None
            The rows each estimate reads on a clustered fit, which set the Student t
            reference of an inferential estimate.""",
            """        reference : ClusterReference or None, default=None
            The rows each estimate reads on a clustered fit, which set the Student t
            reference of an inferential estimate. The fold-evaluated report reads it with
            :meth:`~cleverly.inference.influence.ClusterReference.with_fold_evaluated`.""",
        ),
    ],
)

# --- finding 2: the preflight covers fold targeting -------------------------------------
edit(
    "src/cleverly/estimators/tmle.py",
    [
        (
            """    def _preflight_cluster_validation_folds(self, data: CausalData, folds: Sequence[Folds]) -> None:
        \"\"\"Refuse a fold-evaluated clustered split with a validation fold of one cluster.

        :func:`~cleverly.inference.cluster.cross_validated_variance` takes the centred
        variance of the cluster totals inside each validation fold, so each fold needs at
        least two clusters. The check reads every realized or supplied draw before the
        first learner. :func:`~cleverly.learners.crossfit.random_partition` deals the
        clusters into near-equal counts, so a generated split passes when the fold count
        is at most half the cluster count.
        \"\"\"
        if not self.cv_evaluation or data.cluster is None:
            return""",
            """    def _preflight_cluster_validation_folds(self, data: CausalData, folds: Sequence[Folds]) -> None:
        \"\"\"Refuse a fold-wise clustered split with a validation fold of one cluster.

        Two settings evaluate each validation fold on its own. ``cv_evaluation=True`` takes
        the centred variance of the cluster totals inside each fold
        (:func:`~cleverly.inference.cluster.cross_validated_variance`), and
        ``targeting_scheme="fold"`` builds each fold's estimate with a cluster-robust
        variance of its own rows. Both need at least two clusters in every validation fold.
        The check reads every realized or supplied draw before the first learner.
        :func:`~cleverly.learners.crossfit.random_partition` deals the clusters into
        near-equal counts, so a generated split passes when the fold count is at most half
        the cluster count.
        \"\"\"
        fold_targeting = self.targeting_scheme == "fold"
        if not (self.cv_evaluation or fold_targeting) or data.cluster is None:
            return
        setting = "cv_evaluation=True" if self.cv_evaluation else 'targeting_scheme="fold"'
        stacked = (
            "the stacked report (cv_evaluation=False, CrossFitting(fold_evaluation=False))"
            if self.cv_evaluation
            else 'one pooled fluctuation (targeting_scheme="pooled")'
        )""",
        ),
        (
            """                    raise CapabilityError(
                        "cv_evaluation=True needs at least 2 clusters in every validation "
                        "fold, because the fold-evaluated variance compares cluster totals "
                        f"inside each fold. This split puts {n_clusters} clusters into "
                        f"{draw.n_folds} folds, and fold {fold} holds {held}. Request at "
                        f"most {n_clusters // 2} folds (CrossFitting(n_folds=...)), or use "
                        "the stacked report (cv_evaluation=False, "
                        "CrossFitting(fold_evaluation=False))."
                    )""",
            """                    raise CapabilityError(
                        f"{setting} needs at least 2 clusters in every validation fold, "
                        "because each fold's variance compares cluster totals inside the "
                        f"fold. This split puts {n_clusters} clusters into {draw.n_folds} "
                        f"folds, and fold {fold} holds {held}. Request at most "
                        f"{n_clusters // 2} folds (CrossFitting(n_folds=...)), or use "
                        f"{stacked}."
                    )""",
        ),
    ],
)

# --- finding 3: per-estimate notes ------------------------------------------------------
edit(
    "src/cleverly/_inference_status.py",
    [
        (
            """T_REFERENCE_NOTE: Final[str] = (
    "Intervals and p-values use a Student t reference with J - 2 degrees of freedom, "
    "because the fit reads {clusters} clusters with positive weight mass, fewer than "
    f"{FEW_CLUSTER_THRESHOLD} (Nugent et al. (2024), Section 2.2). A stratum estimate uses "
    "its own cluster count. The df column gives each estimate's degrees of freedom. The "
    "registered few-cluster evidence uses parametric nuisance learners; Wang et al. (2024), "
    "Remark 3, caution against complex learners at about 20 clusters."
)""",
            """T_REFERENCE_NOTE: Final[str] = (
    "An estimate that reads fewer than "
    f"{FEW_CLUSTER_THRESHOLD} clusters with positive weight mass reports its interval and "
    "p-value on a Student t reference with J - 2 degrees of freedom, where J is the count it "
    "reads (Nugent et al. (2024), Section 2.2); a fold-evaluated estimate over V folds takes "
    "min(J - 2, J - V). The fit reads {clusters} such clusters, and the fewest in one "
    "reported stratum is {fewest}. The df column gives each estimate's degrees of freedom, "
    "and 'normal' marks the normal reference. The registered few-cluster evidence uses "
    "parametric nuisance learners; Wang et al. (2024), Remark 3, caution against complex "
    "learners at about 20 clusters."
)""",
        ),
        (
            """NO_T_REFERENCE_BANDS: Final[str] = (
    f"no simultaneous bands: the fit reads fewer than {FEW_CLUSTER_THRESHOLD} clusters with "
    "positive weight mass, and it reports pointwise t intervals only."
)""",
            """NO_T_REFERENCE_BANDS: Final[str] = (
    "no simultaneous bands: an estimate of this fit reads fewer than "
    f"{FEW_CLUSTER_THRESHOLD} clusters with positive weight mass and carries a t reference, "
    "and no source gives a t-calibrated band, so the fit reports pointwise intervals only."
)""",
        ),
    ],
)
edit(
    "src/cleverly/estimators/base.py",
    [
        (
            """            parts.append(T_REFERENCE_NOTE.format(clusters=positive_mass_clusters(data)))""",
            """            assert data.cluster is not None
            parts.append(
                T_REFERENCE_NOTE.format(
                    clusters=positive_mass_clusters(data),
                    fewest=fewest_clusters(
                        data.cluster,
                        data.strata,
                        data.weights if data.is_weighted else None,
                    ),
                )
            )""",
        ),
        (
            """    \"\"\"The cluster count and the size or active-cluster facts behind its status.""",
            """    \"\"\"The cluster count, with the size and positive-mass facts a reader needs.""",
        ),
    ],
)
edit(
    "src/cleverly/longitudinal/estimator.py",
    [
        (
            """                    T_REFERENCE_NOTE.format(
                        clusters=fewest_clusters(
                            self.data.cluster,
                            weights=self.data.weights if self.data.is_weighted else None,
                        )
                    ),""",
            """                    T_REFERENCE_NOTE.format(
                        clusters=(
                            count := fewest_clusters(
                                self.data.cluster,
                                weights=self.data.weights if self.data.is_weighted else None,
                            )
                        ),
                        fewest=count,
                    ),""",
        ),
    ],
)
print("ok")
