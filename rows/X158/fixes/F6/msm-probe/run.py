"""Run the MSM probe.  python run.py MODE N START COUNT OUT.jsonl

MODE ``true``: closed-form Q and g, no library fit.  MODE ``inh``: the library fit with the F2
study's IntervalNormalHazard (oracle Q), then the three estimators on the fit's own density; the
library's estimate must equal ``cur`` to 1e-8 or the run stops.  Seeds: 500,000 + r (n = 2,000)
and 600,000 + r (n = 8,000); the two modes share seeds, so they pair.
"""
import json
import sys

import msm_core as C
import numpy as np

SEED0 = {2000: 500000, 8000: 600000}


def one(mode, n, seed):
    frame = C.LW.alarm_sample(n, seed)
    a = frame["A"].to_numpy(); y = frame["Y"].to_numpy()
    row = dict(seed=seed, n=n, mode=mode)
    for name, iv in C.INTERVALS.items():
        if mode == "true":
            nodes, mass = C.rule(a, iv)
            g = C.true_g(frame)
            g_obs, g_nodes = g(a), g(nodes[None, :])
        else:
            import validate as V
            r = V.library_fit(frame, iv, "inh")
            msm = r.nuisance.msm
            nodes = np.asarray(msm.dose_values[: msm.coarse]); mass = msm.coarse_weights[0]
            d = r.nuisance.density
            g_obs = d.density_at(a)
            g_nodes = np.column_stack([d.density_at(np.full(n, x)) for x in nodes])
        out = C.estimators(y, a, C.oracle_q(frame, a), C.oracle_q(frame, nodes[None, :]),
                           g_obs, g_nodes, nodes, mass, iv)
        if mode != "true":
            lib = np.array([r[k].psi for k in ("msm[(intercept)]", "msm[a]")])
            if np.abs(lib - out["cur"][0]).max() > 1e-8:
                raise RuntimeError(f"seed {seed} {name}: library {lib} vs cur {out['cur'][0]}")
            row[f"{name}_libdiff"] = float(np.abs(lib - out["cur"][0]).max())
        row[name] = {k: dict(beta=v[0].tolist(), se=v[1].tolist(), **v[2]) for k, v in out.items()}
        row[name]["min_g_nodes"] = float(g_nodes.min())
        row[name]["K"] = int(nodes.size)
    return row


if __name__ == "__main__":
    mode, n, start, count, path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    with open(path, "a") as fh:
        for r in range(start, start + count):
            fh.write(json.dumps(one(mode, n, SEED0[n] + r)) + "\n"); fh.flush()
