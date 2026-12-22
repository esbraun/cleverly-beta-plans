"""Equality check of a few registered draws: writes every field; prints no reading."""

import os

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import pickle, sys, warnings
from multiprocessing import get_context

warnings.simplefilter("ignore")
from tests.studies import sparse_arm_support as s
from tests.studies import sparse_arm_support_laws as laws
import cleverly


def job(t):
    warnings.simplefilter("ignore")
    name, rep, off = t
    if off:  # the run commit's DRTMLE with the calibration off
        from cleverly.estimators import DRTMLE

        DRTMLE._calibrates_variance = False
    cell = s.BY_NAME[name]
    probe = s.Probe()
    keep = {}
    orig = laws.fit

    def fit(*a, **k):
        r = orig(*a, **k)
        keep["r"] = r
        return r

    laws.fit = fit
    try:
        try:
            rows = s.one_rep(cell, rep, probe)
        except Exception as e:
            return t, repr(e)
    finally:
        laws.fit = orig
    for est in cell.estimands:
        e = keep["r"][est]
        rows[est]["se"] = float(e.std_error)
        rows[est]["curve"] = e.influence_curve.tobytes()
        rows[est]["status"] = e.inference
        rows[est]["label"] = e.support.label
        rows[est]["mult"] = repr(
            (
                e.pvalue,
                e.effective_df,
                e.leverage and (e.leverage.multiplier, e.leverage.df),
            )
        )
    return t, rows


if __name__ == "__main__":
    print(cleverly.__file__, flush=True)
    jobs = [
        (c.name, r, off)
        for c in s.CELLS
        if c.block == "core"
        for r in range(1 if c.kind == "scale32" else 3)
        for off in ((False, True) if c.kind == "drtmle" else (False,))
    ]
    with get_context("fork").Pool(int(sys.argv[2]), maxtasksperchild=1) as p:
        out = dict(p.imap_unordered(job, jobs, chunksize=1))
    pickle.dump(out, open(sys.argv[1], "wb"))
    print(len(out), sum(isinstance(v, str) for v in out.values()))
