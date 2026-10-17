"""Scratch: bootstrap-t vs BCa on the S2 categorical_k5 truth_boot replicates (same seeds)."""
import os, sys, json, warnings; warnings.simplefilter("ignore")
import numpy as np
from joblib import Parallel, delayed
import tests.long_horizon_pilots as P, tests.long_horizon_design as D
from tests.studies import long_horizon_primary as primary

LABEL = sys.argv[1] if len(sys.argv) > 1 else "S2:categorical_k5|"
OUT = "/home/claude/x39-bt/" + LABEL.strip("|").replace(":", "_")
os.makedirs(OUT, exist_ok=True)
part = next(p for p in P.parts() if p.family == "truth_boot" and LABEL in p.name)
stream = P._stream(part.name)
study, name = stream.scenario
module = D.STUDIES[study]
sc = next(s for s in module.SCENARIOS if s.name == name)
truth = primary.truths(sc)

def q(sorted_, level):
    # order statistics matching the BCa code's convention
    B = len(sorted_)
    lo = max(int(np.floor(level * (B + 1))), 1)
    return sorted_[min(lo, B) - 1]

def one(r):
    path = f"{OUT}/{r}.json"
    if os.path.exists(path):
        return
    warnings.simplefilter("ignore")
    key = (r, D.stream_seed(stream.ident, r))
    res = primary.fit(P._draw(stream, key), sc, module.ESTIMATOR, bootstrap=True)
    est = primary._estimates(res, sc)
    b = res.bootstrap
    rows = {}
    for alias, draws in b.draws.items():
        e = est[alias]; psi = float(e.psi); se = float(e.std_error)
        se_b = np.asarray(b.std_errors[alias], float); d = np.asarray(draws, float)
        ok = np.isfinite(d) & np.isfinite(se_b) & (se_b > 0)
        t = np.sort((d[ok] - psi) / se_b[ok])
        tabs = np.sort(np.abs(t))
        B = len(t)
        hi_t = t[min(int(np.ceil(0.975 * (B + 1))), B) - 1]
        lo_t = t[max(int(np.floor(0.025 * (B + 1))), 1) - 1]
        sym = tabs[min(int(np.ceil(0.95 * (B + 1))), B) - 1]
        bl, bh = e.bootstrap.ci
        rows[alias] = dict(psi=psi, se=se, truth=float(truth[alias + primary.BCA_SUFFIX]) if alias + primary.BCA_SUFFIX in truth else float(truth[alias]),
                           bca=[float(bl), float(bh)], boot_t=[psi - hi_t * se, psi - lo_t * se],
                           sym_t=[psi - sym * se, psi + sym * se], wald=[float(e.ci[0]), float(e.ci[1])],
                           boot_se=float(np.std(d[ok], ddof=1)), mean_se_b=float(np.mean(se_b[ok])))
    with open(path + ".tmp", "w") as f:
        json.dump(rows, f)
    os.replace(path + ".tmp", path)

Parallel(n_jobs=int(os.environ.get("JOBS", 4)))(delayed(one)(r) for r in range(int(os.environ.get("FROM", 0)), int(os.environ.get("TO", 400))))
print("complete")
