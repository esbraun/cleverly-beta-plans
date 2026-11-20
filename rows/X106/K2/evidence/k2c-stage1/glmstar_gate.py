"""K2c stage 1: glmstar path ratio for the K2c-2 gate, pre-polish KKT and polish counts, determinism.

Binary default-grid path, n = 66,667 (survey law, unit weights), p = 4 and 20; median of five
alternating runs per arm, threads 1. The glmstar arm is the survey adapter (bench_glmstar.py):
LogNet on _Problem.z, standardize=False, FastNetControl(thresh=1e-14, maxit=1e8, fdev=0, devmax=1),
then the built-in _solve on penalties whose KKT exceeds 1e-10. Side install: /tmp/claude-0/k2c-survey/glmstar.
"""
import os, sys, json, statistics, time, warnings
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-11-18", "k2c-libraries"))
from survey_common import *  # sets threads to 1, imports L
add_path("glmstar")
from glmnet import LogNet
from glmnet.paths.fastnet import FastNetControl
import glmnet, importlib.metadata as md

def glm_arm(d):
    s = time.perf_counter()
    m = LogNet(lambda_values=d.lams, standardize=False, fit_intercept=True,
               control=FastNetControl(thresh=1e-14, maxit=10**8, fdev=0.0, devmax=1.0))
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        m.fit(d.z, d.t, sample_weight=d.prob.w)
    tg = time.perf_counter() - s
    tp, worst, npol = polish(d, m.intercepts_, m.coefs_)
    pre = kkts(d, m.intercepts_, m.coefs_)
    return tg + tp, m, pre, npol, worst, len(caught)

print(json.dumps({"glmstar": md.version("glmstar"), "module": glmnet.__file__}))
for p in (4, 20):
    d = setup(66_667, p)
    ours_t, glm_t, digests = [], [], []
    for r in range(5):
        order = ("ours", "glm") if r % 2 == 0 else ("glm", "ours")
        for arm in order:
            if arm == "ours":
                ours_t.append(ours(d)[0])
            else:
                t, m, pre, npol, worst, nwarn = glm_arm(d)
                glm_t.append(t)
                digests.append(m.coefs_.tobytes() + m.intercepts_.tobytes())
    below = d.lams < d.null
    out = {"p": p, "ours_s": round(statistics.median(ours_t), 3), "glmstar_total_s": round(statistics.median(glm_t), 3),
           "path_ratio": round(statistics.median(ours_t) / statistics.median(glm_t), 3),
           "prepolish_max_kkt": float(f"{pre[below].max():.3g}"), "prepolish_median_kkt": float(f"{np.median(pre[below]):.3g}"),
           "polished": npol, "penalties_below_null": int(below.sum()), "polish_worst_kkt": float(f"{worst:.3g}"),
           "warnings": nwarn, "glmstar_bitwise_5_runs": len(set(digests)) == 1}
    print(json.dumps(out), flush=True)
