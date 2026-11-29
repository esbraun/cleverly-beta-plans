"""Truth-cell SE check through the study pipeline: secheck2.py LAW R jobs seedbase n1,n2,..."""
import sys, time, warnings, json, math
import numpy as np
from multiprocessing import Pool
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static as study
name, R, jobs, base, ns = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), [int(v) for v in sys.argv[5].split(",")]
m = law.LAWS[name]; nm = law.effect_names(m); rt = [r for r in law.RATIOS if f"{name}_{r}" in study.EFFICIENCY_BOUNDS]
def one(arg):
    n, r = arg; warnings.simplefilter("ignore"); t = time.process_time()
    try:
        res = law.fit(m, m.draw(n, base + 7919 * n + r), "truth", seed=r)
        psi = [res[e].psi for e in nm]; se = [res[e].std_error for e in nm]
        return psi, se, time.process_time() - t
    except Exception as x:
        return None
tr = study.truths(name); truth = np.array([tr[e] for e in nm])
out = {}
with Pool(jobs) as p:
    for n in ns:
        res = p.map(one, [(n, r) for r in range(R)]); ok = [x for x in res if x]
        psi = np.array([x[0] for x in ok]); se = np.array([x[1] for x in ok])
        eff = np.array([study.EFFICIENCY_BOUNDS[f"{name}_{e}"] for e in nm]) / np.sqrt(n)
        sd = psi.std(axis=0, ddof=1); ratio = se.mean(axis=0) / sd
        cover = (np.abs(psi - truth) <= 1.959964 * se).mean(axis=0)
        out[n] = sd
        print(json.dumps({"law": name, "n": n, "R": len(ok), "refused": R - len(ok), "effects": nm,
            "se_ratio": np.round(ratio, 3).tolist(), "mcse": np.round(ratio / np.sqrt(2 * (len(ok) - 1)), 3).tolist(),
            "sd_over_eff": np.round(sd / eff, 3).tolist(), "se_over_eff": np.round(se.mean(axis=0) / eff, 3).tolist(),
            "coverage": np.round(cover, 3).tolist(), "bias_over_sd": np.round((psi.mean(axis=0) - truth) / sd, 3).tolist(),
            "sec": round(float(np.mean([x[2] for x in ok])), 3)}), flush=True)
lx = np.log(ns); ly = np.log(np.array([out[n] for n in ns]))
print(json.dumps({"law": name, "sd_slope": np.round(np.polyfit(lx, ly, 1)[0], 3).tolist()}))
