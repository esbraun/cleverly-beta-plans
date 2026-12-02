"""Driver: python run_engine.py LAW_SLOPE N SEEDS OUT [configs]"""
import sys, json, time, os
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from engine import *

CONFIGS = {
    # name: (e kind, imputation kind, coupling probs)
    "sel_plan": ("sel", "plan", None),
    "orc_plan": ("orc", "plan", None),
    "orc_null": ("orc", "null", None),
    "sel_null": ("sel", "null", None),
    "sel_latorc": ("sel", "latent", "true"),
    "orc_latorc": ("orc", "latent", "true"),
    "sel_lathat": ("sel", "latent", "hat"),
    "sel_latlog": ("sel", "latent", "log"),
    "main_plan": ("main", "plan", None),
    "main_latorc": ("main", "latent", "true"),
}


def run(slope, n, seeds, out, configs):
    lo = bound(n)
    with open(out, "a") as fh:
        for s in seeds:
            t0 = time.time()
            real = L.draw_law("L2", n, s, slope=slope)
            X = real[COLS].to_numpy(float); A = real["A"].to_numpy(int); Y = real["Y"].to_numpy(float)
            w, b = X[:, :4], X[:, 4:]
            g0 = L.propensity(w, b)
            mu = np.column_stack([L.outcome_mean("L2", 0.0, w, b, slope=slope), L.outcome_mean("L2", 1.0, w, b, slope=slope)])
            es = {"orc": np.clip(g0, lo, 1 - lo)}
            if any(CONFIGS[c][0] == "sel" for c in configs):
                es["sel"] = np.clip(crossfit_e(X, A, s), lo, 1 - lo)
            if any(CONFIGS[c][0] == "main" for c in configs):
                es["main"] = np.clip(crossfit_e(X, A, s, kind="main"), lo, 1 - lo)
            refs = {}
            for c in configs:
                ek, imp, cp = CONFIGS[c]
                e = es[ek]
                if ek not in refs:
                    refs[ek] = reference_fits(X, A, Y, e, s)
                q, p0, p1 = refs[ek]
                if cp == "log":
                    cpl = np.empty((len(A), 2))
                    for tr, te in StratifiedKFold(10, shuffle=True, random_state=s + 2).split(X, A):
                        for a in (0, 1):
                            idx = tr[A[tr] == a]
                            cpl[te, a] = LogisticRegression(max_iter=3000).fit(X[idx], Y[idx]).predict_proba(X[te])[:, 1]
                else:
                    cpl = mu if cp == "true" else (np.clip(q, 0.01, 0.99) if cp == "hat" else None)
                m = unit_means(imp, A, Y, ref=(p0, p1), cpl=cpl)
                M = surface(imp, mu, g0, ref=(p0, p1), cpl=cpl)
                res = pipelines_on(X, e, m, M, lo, s)
                rec = dict(slope=slope, n=n, seed=s, config=c, p0=p0, p1=p1, psi_n=float((m[:, 1] - m[:, 0]).mean()),
                           rmse_e_g0=float(np.sqrt(np.mean((e - np.clip(g0, lo, 1 - lo)) ** 2))), res=res)
                fh.write(json.dumps(rec) + "\n"); fh.flush()
            print(s, round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    slope = float(sys.argv[1]); n = int(sys.argv[2])
    a, bb = sys.argv[3].split("-"); seeds = range(int(a), int(bb) + 1)
    run(slope, n, seeds, sys.argv[4], sys.argv[5].split(","))
