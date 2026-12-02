"""Entry-style direct simulations of the cell B witness candidates on L2 at n = 4000 (rev A3-5 screen).

Draw j uses seed 9,700,000 + j, a range no design stream uses, and both candidates fit the same
draw (paired). Each fit records its TMLE estimate and SE, its time, and the remainder diagnostics of
oracle.diagnose. The declared entry run is stage 0b's, on stream a3-stage0b (design.py).

Usage: [ENTRY_ONLY=a,b] CLEVERLY_TMLE=... python3 entry_cand.py START STOP OUT.jsonl [JOBS]
"""
import json
import os
import sys
import time
from multiprocessing import get_context

import oracle as O
import probe_b as P

core, L, D = O.core, O.L, O.core.D
from sklearn.neural_network import MLPClassifier  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

BASE = 9_700_000


def mlp(seed):
    return make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(32,), alpha=1e-2, max_iter=2000,
                                                         early_stopping=True, n_iter_no_change=20,
                                                         random_state=seed))


def sl_basis(seed, n):
    """P-ok's binary outcome library plus P-qg's outcome learner (logistic on L1's basis)."""
    from cleverly import SuperLearner
    library = list(L._p_ok(True, n, seed)[0].library) + [("basis", core._p_qg(True, n, seed)[0])]
    return SuperLearner(library=library, n_folds=3, random_state=seed)


#: name: (outcome learner, propensity learner), each a function of (seed, n).
CANDIDATES = {
    "sl_hgb2_es": (P.sl_outcome, lambda s, n: P.hgb2_es(s)),
    "sl_mlp": (P.sl_outcome, lambda s, n: mlp(s)),
    "slbasis_hgb2": (sl_basis, lambda s, n: P.hgb2(s)),
    "basis_hgb2": (P.l1_basis, lambda s, n: P.hgb2(s)),
}
#: ENTRY_ONLY picks candidates. The screen ran sl_hgb2_es and sl_mlp on draws 0 to 41, sl_hgb2_es
#: alone on 42 to 599 (the machine was shared), then slbasis_hgb2 and basis_hgb2 into entry_cand2.jsonl
#: on its first draws, and slbasis_hgb2 alone after that.
if os.environ.get("ENTRY_ONLY"):
    CANDIDATES = {k: v for k, v in CANDIDATES.items() if k in os.environ["ENTRY_ONLY"].split(",")}


def one(j):
    seed = BASE + j
    frame = L.draw_law("L2", 4000, seed, slope=D.SLOPE)
    fs = core.fit_seed("a3-cand", seed)
    out = dict(j=j, seed=seed)
    for name, (q, g) in CANDIDATES.items():
        t0 = time.time()
        try:
            res, est = P.fit_variant(frame, q(fs, 4000), g(fs, 4000), fs)
        except Exception as exc:
            out[name] = dict(error=f"{type(exc).__name__}: {exc}"[:300])
            continue
        d = O.diagnose(frame, res)
        d.update(psi=float(est.psi), se=float(est.std_error), secs=time.time() - t0)
        out[name] = d
    return out


if __name__ == "__main__":
    start, stop, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    done = set()
    try:
        done = {json.loads(x)["j"] for x in open(path)}
    except FileNotFoundError:
        pass
    with get_context("spawn").Pool(jobs) as pool, open(path, "a") as fh:
        for rec in pool.imap_unordered(one, [j for j in range(start, stop) if j not in done]):
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
