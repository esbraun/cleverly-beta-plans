import numpy as np, pandas as pd
from scipy.stats import norm, kurtosis
from tests.studies import longitudinal_repeated_crossfit as s
r = pd.read_csv("tests/diagnostics/x46_sizing/rows.csv.gz")
name = s.D_CONTRASTS["static"]
z = norm.ppf(0.995); L4 = np.log(4)
for sc in ("law_d_ltmle","law_d_sdr"):
    out = {}
    for st in ("d@2000","d@8000"):
        g = r[(r.set==st)&(r.scenario==sc)&(r.name==name)]
        e = (g.psi_med-g.truth).to_numpy()
        out[st] = (np.log(e.std(ddof=1)), kurtosis(e, fisher=False), len(e), np.log(g.se_med.mean()), g.se_med.std()/g.se_med.mean())
    L2,k2,n2,S2,c2 = out["d@2000"]; L8,k8,n8,S8,c8 = out["d@8000"]
    sl = (L8-L2-0.5*L4)/(2*L4)
    R=800
    v = ((k2-1)/(4*R) + (k8-1)/(4*R))/(4*L4**2)
    sd = np.sqrt(v); h = z*sd
    def P(m): return float(max(0.0, norm.cdf((-0.375-h-m)/sd)-norm.cdf((-0.625+h-m)/sd)))
    pilot_sd = np.sqrt((k2-1)/(4*n2)+(k8-1)/(4*n8))/(2*L4)
    print(sc, "kurt", round(k2,2), round(k8,2), "slope", round(sl,4), "sd", round(sd,4), "h", round(h,4), "pass", round(P(sl),4), "pilot sd", round(pilot_sd,4))
    srep = (S8-S2-0.5*L4)/(2*L4); print("  reported slope", round(srep,4), "cv", round(c2,3), round(c8,3))
