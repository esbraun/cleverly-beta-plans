import sys, numpy as np, pandas as pd
for f in sys.argv[1:]:
    d = pd.read_csv(f); out = [f.split('/')[-1][:-4]]
    if "p0_err" in d: out += [f"known regime {q}: need {(d[q+'_err']**2).mean()/d[q+'_var'].mean()-1:.2f} cov {np.mean(d[q+'_err']**2<3.8415*d[q+'_var']):.3f}" for q in ("p0", "p1")]
    out.append(f"C<0 {np.mean(d.raw<0):.2f}")
    for l in (.25, .5): 
        for nm in ("value", "none", "all"):
            e, v = d[nm+"_err"], d[nm+"_var"]; z = v < 1e-14; w = v + np.maximum(d.raw.clip(lower=0), l*d.sq)*~z; out.append(f"{l}{nm} {np.where(z, abs(e)<1e-9, e**2<3.8415*w).mean():.3f}/{np.sqrt(w[~z]).mean()/np.sqrt(v[~z]).mean():.2f}")
    print(" ".join(out))
