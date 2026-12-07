import json, sys, numpy as np
for path in sys.argv[1:]:
    R = [json.loads(l) for l in open(path)]; ok = [r for r in R if "error" not in r]
    print(path, len(ok), "fits", len(R)-len(ok), "errors", [r["error"] for r in R if "error" in r][:1])
    for j, k in enumerate(("msm[(intercept)]", "msm[a]")):
        psi = np.array([r[k][0] for r in ok]); se = np.array([r[k][1] for r in ok])
        for tn in ("truth_trap", "truth_int"):
            tt = ok[0][tn][j]; cov = np.mean(np.abs(psi-tt) <= 1.96*se)
            print(f"  {k:18s} vs {tn:10s}={tt:+.4f}: mean={psi.mean():+.4f} bias={psi.mean()-tt:+.4f} ({(psi.mean()-tt)/(psi.std()/np.sqrt(len(psi))):+.1f} MCSE) sd={psi.std():.4f} se={se.mean():.4f} cov={cov:.3f} label={ok[0][k][2]}")
