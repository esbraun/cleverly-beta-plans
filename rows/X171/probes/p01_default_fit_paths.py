"""X171 p01: the shipped default fit on law CT, and path agreement (C2, C5, C7).

Run from a cleverly-tmle clone: python <plans>/rows/X171/probes/p01_default_fit_paths.py [n]
"""
import sys, time, tempfile, os, warnings
import numpy as np
sys.path.insert(0, os.getcwd())
import cleverly
from tests.studies import continuous_time_longitudinal as study
from tests.studies import continuous_time_longitudinal_law as laws

n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
frame = laws.sample_ct(n, 20261210)
print("rows", len(frame), "units", n, "distinct stops", frame["stop"].nunique())

def run(**over):
    est = study.engine(("always", "never", "rule"))
    for k, v in over.items():
        setattr(est, k, v)
    t0 = time.perf_counter()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        res = study.fit_with(frame, est)
    dt = time.perf_counter() - t0
    return res, dt, w

res, dt, w = run()
print(f"default fit (n_jobs=1): {dt:.1f}s; warnings: {[str(x.message)[:120] for x in w]}")
truth = laws.TRUTHS["ct"]
labels = {}
for name, e in res.items():
    labels.setdefault(e.support.label, 0); labels[e.support.label] += 1
print("labels", labels)
for name, e in list(res.items())[:40]:
    tr = truth.get(name, np.nan)
    print(f"  {name:45s} psi={e.psi:.4f} se={np.sqrt(e.variance):.4f} truth={tr:.4f} label={e.support.label} "
          f"{'' if e.support.label=='supported' else (e.support.reason or '')[:90]}")
print(res.summary())
fr = res.to_frame(); print(fr.columns.tolist()); print(fr.head(3))
# summary vs to_frame vs mapping
m = {k: v.psi for k, v in res.items()}
col = "estimand" if "estimand" in fr.columns else fr.columns[0]
fpsi = dict(zip(fr[col], fr["psi"]))
print("to_frame==mapping:", all(np.isclose(fpsi[k], m[k], rtol=0, atol=0) for k in m if k in fpsi), len(fpsi), len(m))
# save/load
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "r.joblib"); res.save(p)
    back = cleverly.load(p)
    print("save/load equal psi/se/label:", all(back[k].psi == res[k].psi and back[k].variance == res[k].variance
          and back[k].support.label == res[k].support.label for k in res))
    print("loaded summary renders:", len(str(back.summary())) > 0)
# random_state repeat
res2, dt2, _ = run()
print(f"repeat equal: {all(res2[k].psi == res[k].psi and res2[k].variance == res[k].variance for k in res)} ({dt2:.1f}s)")
# n_jobs=4
res4, dt4, _ = run(n_jobs=4)
print(f"n_jobs=4 equal: {all(res4[k].psi == res[k].psi and res4[k].variance == res[k].variance for k in res)} ({dt4:.1f}s)")
# memory budget (stream)
from cleverly.survival import longitudinal as L
resm, dtm, wm = run(max_memory_bytes=200 * 2**20)
print(f"max_memory_bytes=200MiB equal: {all(resm[k].psi == res[k].psi and resm[k].variance == res[k].variance for k in res)} ({dtm:.1f}s)")
print("protocol members:", {a: hasattr(res, a) for a in ("covariance", "influence_curves", "psi", "method", "parameter_keys", "provenance", "identified_effect", "fit_warnings")})
print("validate:", res.validate())
