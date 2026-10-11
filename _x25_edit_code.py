from pathlib import Path
p = Path("src/cleverly/longitudinal/estimator.py")
s = p.read_text(encoding="utf-8")
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)

rep('''    def _refuse_cross_fitted_design(self, data: LongitudinalData) -> None:
        """Refuse the cross-fitted designs this package has no result for.

        Both facts are about the data rather than the declaration, so neither can be
        asked at construction: ``family`` may be inferred from the outcome, and ``id=``
        is named when ``fit`` is called. Both are asked before the split is drawn, so a
        refused design pays for no fold generation and no learner.

        A single-fold fit is left alone in each case. It trains on every row, so there is
        no held-out row whose outcome sets the scale it is scored on, and no fold boundary
        for a cluster to be split across.
        """
        if self.n_folds <= 1:
            return
        if data.cluster is not None:
            raise LongitudinalError(
                "cross-fitted longitudinal TMLE has no clustered result. A grouped draw "
                "keeps each cluster whole, and the package has not written the "
                "cluster-summed variance of the targeted recursion under one; "
                "docs/roadmap.md X25 tracks this work. "
                "Fit in sample (CrossFitting(enabled=False), or "
                "n_folds=1 on the engine), which reports a cluster-robust variance, or "
                "drop id= from fit."
            )
        if data.family''', '''    def _refuse_unbounded_cross_fitted_scale(self, data: LongitudinalData) -> None:
        """Refuse a cross-fitted continuous outcome without a declared ``q_bounds``.

        The family is a fact about the data rather than the declaration, so it cannot be
        asked at construction: ``family`` may be inferred from the outcome. It is asked
        before the split is drawn, so a refused design pays for no fold generation and no
        learner.

        A single-fold fit is left alone. It trains on every row, so there is no held-out
        row whose outcome sets the scale it is scored on.
        """
        if self.n_folds <= 1:
            return
        if data.family''')

rep('''        The split reads ``n`` and the seed and nothing else.  It used to be stratified on''',
'''        The split reads ``n``, the seed and, with ``id=``, the cluster labels, and nothing
        else.  With ``id=`` the draw is grouped: every cluster lands whole in one fold, so a
        validation fold shares no cluster with its training complement.  It used to be stratified on''')

rep('''        self._refuse_cross_fitted_design(prepared)''', '''        self._refuse_unbounded_cross_fitted_scale(prepared)''')

rep('''        folds = self._folds(prepared)
        scaler = self._scaler(prepared)''', '''        folds = self._folds(prepared)
        # Checked at the call site rather than inside ``_folds``, so that a subclass that
        # draws its own split is held to the same rule: a cluster split across folds puts a
        # unit's own cluster in the training fold of the rows it predicts.  A no-op without
        # clusters.
        check_integrity(folds, cluster=prepared.cluster)
        scaler = self._scaler(prepared)''')

rep('''        The point estimate stands.  The inference reference, section *Clusters*, gives
        the reason.  ``id=`` is taken in sample only.''', '''        The point estimate stands.  The inference reference, section *Clusters*, gives
        the reason.  Under cross-fitting the outer split is drawn whole-cluster and the
        Super Learner folds inside each regression are grouped on the same labels.''')

rep('''    ``LTMLE._refuse_cross_fitted_design`` refuses ``id=`` above one fold before this runs,
    so a fit can take ``"few_cluster_plugin"`` only. ``LTMLE.fit`` and the''', '''    A cross-fitted fit takes the same status as an in-sample fit: the targeting pools every
    follower, so the curve is centred at the pooled estimate and the folds do not enter the
    count.  A fit can take ``"few_cluster_plugin"`` only. ``LTMLE.fit`` and the''')

rep('''    ``in_sample``, ``cross_fit`` or ``cluster``.  Only a binary outcome, static regimens, one''',
'''    ``in_sample``, ``cross_fit``, ``cluster`` (clustered, in sample) or ``cluster_cross_fit``
    (clustered, cross-fitted, whose replicates redraw a grouped split).  Only a binary outcome, static regimens, one''')
rep('''    if data.cluster is not None:
        fit = "cluster"
    elif folds.n_folds > 1:''', '''    if data.cluster is not None:
        fit = "cluster_cross_fit" if folds.n_folds > 1 else "cluster"
    elif folds.n_folds > 1:''')
p.write_text(s, encoding="utf-8", newline="\n")
