"""J2d registered cells: record each guarded fit's prediction, then run the guard as usual."""
import json, os
try:
    from cleverly.longitudinal import _memory_guard as G
except Exception:  # pragma: no cover
    G = None
if G is not None:
    _real_counts = G.fit_counts

    _real_check = G.check_fit

    _seen = {}
    _cap = int(os.environ.get("J2D_CELLS_MAX", "0"))  # > 0: skip a shape's fits after this many records

    def _check(estimator, data, **counts):
        c = _real_counts(estimator, data, **counts)
        shape = (c.family, c.n, c.n_times, c.plans, c.folds, c.width, c.bins, c.repeats, c.bootstrap)
        _seen[shape] = _seen.get(shape, 0) + 1
        if _cap and _seen[shape] > _cap:
            from cleverly.exceptions import DataError
            raise DataError("J2D_CELLS_MAX: shape already recorded")  # recordable: the harness moves on
        rec = dict(study=os.environ.get("J2D_STUDY"), family=c.family, n=c.n, T=c.n_times, plans=c.plans,
                   folds=c.folds, jobs=c.jobs, bootstrap=c.bootstrap, repeats=c.repeats,
                   predicted=int(G.predicted_bytes(c)), in_range=bool(G.in_range(c)),
                   width=c.width, bins=c.bins, horizons=len(c.horizons), causes=c.causes, panel=c.panel_bytes,
                   outside=G.outside_range(c))
        with open(os.environ["J2D_CELLS_OUT"], "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        return _real_check(estimator, data, **counts)

    G.check_fit = _check
