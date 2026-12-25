"""Study statistics from pilot draws: python read.py FILE... mean SE / SD(error) with zero SEs kept, as performance.py; raw and clipped additions."""
import sys, numpy as np, pandas as pd
print("file draws target se0 need raw clipped | today plan square (+-) | condcov today plan | meanSE/sd today plan square (+- plan) | rms plan excl0 | bias/sd | len plan sq | mover today plan")
rng = np.random.default_rng(1)
for f in sys.argv[1:]:
    d = pd.read_csv(f); c0 = d.raw.to_numpy()
    for nm in ("value", "none", "all"):
        e, v = d[nm + "_err"].to_numpy(), d[nm + "_var"].to_numpy(); z = v < 1e-14; k = ~z
        if k.sum() < 5: print(f, nm, "all SE 0"); continue
        w = v + np.maximum(c0, 0) * k; s = v + (d.sq.to_numpy() if "sq" in d else np.nan * v) * k; cov = lambda q: np.where(z, abs(e) < 1e-9, e**2 < 3.8415 * q); m = v[k].mean(); R = lambda q: np.sqrt(np.where(z, 0, q)).mean() / e.std(ddof=1)
        bs = [np.sqrt(np.where(z, 0, w))[i].mean() / e[i].std(ddof=1) for i in (rng.integers(0, len(e), len(e)) for _ in range(300))]
        mv = f"{d[nm+'_mover_today'].mean():.3f} {d[nm+'_mover'].mean():.3f}" if nm + "_mover_today" in d else ""
        print(f"{f.split('/')[-1][:-4]:14} {len(d):6} {nm:5} {z.mean():.3f} {(e[k]**2).mean()/m-1:.3f} {c0[k].mean()/m:.3f} {np.maximum(c0,0)[k].mean()/m:.3f} | {cov(v).mean():.4f} {cov(w).mean():.4f} {cov(s).mean():.4f} ({np.sqrt(.07/len(e)):.4f}) | {cov(v)[k].mean():.3f} {cov(w)[k].mean():.3f} | {R(v):.3f} {R(w):.3f} {R(s):.3f} ({np.std(bs):.3f}) | {np.sqrt(w[k].mean()/(e[k]**2).mean()):.3f} | {e.mean()/e.std():+.3f} | {np.sqrt(w[k]).mean()/np.sqrt(v[k]).mean():.3f} {np.sqrt(s[k]).mean()/np.sqrt(v[k]).mean():.3f} | {mv}")
