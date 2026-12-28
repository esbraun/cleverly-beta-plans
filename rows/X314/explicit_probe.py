"""After the review patch, run explicit_probe.py ABS_LIBRARY ABS_BASE S b01 0 40 OUT 4.
Uses fit_probe's arguments. Counts positive-weight production endpoints at explicit bounds.
"""

import json
import sys
from multiprocessing import get_context
from pathlib import Path
from unittest.mock import patch

import fit_probe


def job(i):
    import tests

    # The lean harness has tests/studies only.
    if len(tests.__path__) == 1:
        tests.__path__.append(str(Path(fit_probe.HARNESS).parent / "tmle" / "tests"))
    from cleverly.estimators import DRTMLE, _treatment_dispatch as dispatch

    solve = dispatch.solve_treatment
    hits = []

    def record(a, p, h, w, *args, **kw):
        fit, audit = solve(a, p, h, w, *args, **kw)
        q = fit.propensity[w > 0]
        lo, hi = kw["bounds"]
        hits.append(int(((q == lo) | (q == hi)).sum()))
        return fit, audit

    original = DRTMLE.fit
    labels = {}

    def assess(*args, **kwargs):
        result = original(*args, **kwargs)
        labels.update({k: v.support.label for k, v in result.single().estimates.items()})
        return result

    with patch.object(dispatch, "solve_treatment", record), patch.object(DRTMLE, "fit", assess):
        row = fit_probe.job(i)
    row.update(explicit=max(hits, default=None), labels=labels)
    return row


if __name__ == "__main__":
    first, last, out, workers = sys.argv[5:]
    with get_context("spawn").Pool(int(workers)) as pool, open(out, "x") as stream:
        for row in pool.imap_unordered(job, range(int(first), int(last))):
            print(json.dumps(row), file=stream, flush=True)
