"""Read the library-path check: coverage of the MSM coefficients, init vs Y - Q* SE."""
import glob, json, sys
import numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/msm-resid")
import msm_core_main as C
rows = [json.loads(l) for f in sorted(glob.glob("results.jsonl")) for l in open(f)]
print("R =", len(rows), "unique seeds", len({r["seed"] for r in rows}))
z = 1.959963984540054
for name, iv in C.INTERVALS.items():
    t = np.asarray(C.truth(iv), float)
    b = np.array([r[name]["beta"] for r in rows]); rb = np.array([r[name]["ref_beta"] for r in rows])
    si = np.array([r[name]["se_init"] for r in rows]); ss = np.array([r[name]["se_star"] for r in rows])
    rs = np.array([r[name]["ref_se_star"] for r in rows])
    ci = np.abs(b - t) <= z * si; cs = np.abs(b - t) <= z * ss
    d = ci.astype(float) - cs.astype(float)
    print(f"[{name}] truth {t.round(5)}  edges all match {all(r[name]['edges_match'] for r in rows)}")
    print(f"  max|beta-ref| {np.abs(b-rb).max():.2e}  max|se_star/ref-1| {np.abs(ss/rs-1).max():.2e}")
    print(f"  emp sd {b.std(0,ddof=1).round(5)}  mean se init {si.mean(0).round(5)}  star {ss.mean(0).round(5)}")
    for j in range(b.shape[1]):
        R = len(b)
        print(f"  coef {j}: cov init {ci[:,j].mean():.4f}  star {cs[:,j].mean():.4f}  "
              f"gain {d[:,j].mean():+.4f} (MCSE {d[:,j].std(ddof=1)/np.sqrt(R):.4f}; "
              f"discordant {int((d[:,j]!=0).sum())})  se ratio init/star {np.mean(si[:,j]/ss[:,j]):.4f}")
