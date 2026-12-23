"""X313 development pilot: save the per-cluster pieces of each clustered arm estimate.

Run from the cleverly-tmle checkout (lean is enough):
  PYTHONPATH=. .venv/bin/python <this file> OUT KIND LAW J|- START STOP
KIND `few`: the laws of few_cluster_point_laws at J clusters, FIT from the env (default in-sample).
KIND `sparse`: a cell of sparse_arm_support. Seeds here are the pilot's own (root 313).
"""
import os, sys, pickle, warnings, zlib
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np
warnings.simplefilter("ignore")
from cleverly.estimators import _arm_leverage as al

PIECES = {}
_old = al._piece
def piece(h, w, cluster, residual):
    out = _old(h, w, cluster, residual)
    if cluster is not None:
        cl = np.divide(h, w, out=np.zeros_like(h), where=w > 0)
        s, t = (w * cl * cl), (w * w * cl * cl)
        n = CODES
        f = lambda v: np.bincount(cluster.astype(int), weights=v, minlength=n)
        r = h * (residual if residual is not None else np.nan)
        PIECES[(out.leverage, out.leverage_square, out.count, out.residual)] = (
            f(s) / s.sum(), f(t) / t.sum(), f(r))
    return out
al._piece = piece
CODES = 0

def fold_of(e, codes):
    if e.partition is None: return None
    out = np.zeros(codes.max() + 1, int)
    for v, idx in enumerate(e.partition.folds): out[codes[np.asarray(idx)]] = v
    return out

def record(result, truths, codes, w):
    rows = []
    for name, e in result.estimates.items():
        if e.leverage is None or name not in truths:
            continue
        lev = e.leverage
        arms = [(a.gradient,) + PIECES[(a.leverage, a.leverage_square, a.count, a.residual)]
                for a in lev.arms]
        ratio = e.scale == "ratio"
        value = float(e.log_psi) if ratio else float(e.psi)
        rows.append(dict(name=name, err=value - (np.log(truths[name]) if ratio else truths[name]),
            curve=np.bincount(codes, weights=np.asarray(e.influence_curve), minlength=CODES),
            wmass=np.bincount(codes, weights=w, minlength=CODES),
            w2=np.bincount(codes, weights=w * w, minlength=CODES), n=e.n,
            base=float(lev.total_variance), m=float(lev.multiplier), var=float(e.variance),
            ref=e.reference_df, df=e.effective_df, label=lev.label_count, conc=lev.concentrated,
            cap=lev.cap_count, inf=e.inference, arms=arms, fold=fold_of(e, codes)))
    return rows

def few(law, J, rep, fit):
    from tests.studies import few_cluster_point_estimands as s, few_cluster_point_laws as L
    seed = zlib.crc32(f"x313-{law}-{J}-{rep}".encode())
    frame = L.draw(law, J, seed)
    opt = os.environ.get("OPT", "plain")
    r = s.fit_result(fit, opt, law, frame, J)
    return r, s.truths(opt, s.law(law)), np.unique(frame["cluster"], return_inverse=True)[1], np.ones(len(frame))

def sparse(cell, J, rep, fit):
    from tests.studies import sparse_arm_support as s, sparse_arm_support_laws as L
    if cell == "W_heavy_cl":
        base = s.BY_NAME["C4"]; law = dict(s._weighted(0.15, 0.7, 1.0), wclust=True, J=60, M=20)
        import dataclasses; c = dataclasses.replace(base, law=law, clustered=True)
        truths = L.law_truths(dict(law, type="mix"), None)
    else:
        c = s.BY_NAME[cell]; truths = s.inputs()["truths"][cell]
    rng = np.random.default_rng([313, zlib.crc32(cell.encode()), rep])
    d, cov = L.draw(c.law, rng)
    r = L.fit(c.law, d, cov, estimands=c.estimands, cross_fit=c.cross_fit, clustered=c.clustered,
              learner=c.learner, random_state=rep, modifier=c.modifier)
    data = r.data
    return r, truths, np.unique(np.asarray(data.cluster), return_inverse=True)[1], np.asarray(data.weights, float)

if __name__ == "__main__":
    out, kind, law, J, a, b = sys.argv[1:7]
    fit = os.environ.get("FIT", "tmle_in_sample_known")
    draw = {"few": few, "sparse": sparse}[kind]
    rows, errors = [], []
    for rep in range(int(a), int(b)):
        try:
            PIECES.clear()
            CODES = 2000
            r, tr, codes, w = draw(law, None if J == "-" else int(J), rep, fit)
            CODES = 2000
            k = codes.max() + 1
            for x in record(r, tr, codes, w):
                for q in ("curve", "wmass", "w2"): x[q] = x[q][:k]
                x["arms"] = [(g, l[:k], q_[:k], R[:k]) for g, l, q_, R in x["arms"]]
                x["rep"] = rep; rows.append(x)
        except Exception as error:
            errors.append((rep, repr(error)[:300]))
    tag = f"{kind}-{law}-{J}-{fit+'.'+os.environ.get('OPT','plain') if kind=='few' else 'cell'}-{a}"
    pickle.dump(dict(rows=rows, errors=errors), open(os.path.join(out, tag + ".pkl"), "wb"))
    print(tag, len(rows), len(errors), errors[:1])
