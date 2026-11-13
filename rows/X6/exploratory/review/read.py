import glob, numpy as np, pandas as pd
d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("out_*.csv"))])
d = d[d["error"].fillna("") == ""]
print("draws", d.draw.nunique())
rows=[]
for name, g in d.groupby("estimand", sort=False):
    sd = g.estimate.std(ddof=1)
    r = g.se_mb / g.se_ic
    rows.append(dict(estimand=name.replace("cif_regimen","cif").replace("ate_regimen[treated vs control, ","rd["),
        n=len(g), ic_ratio=g.se_ic.mean()/sd, pv_ratio=g.se_mb.mean()/sd,
        pv_over_ic=r.mean(), pv_over_ic_se=r.std(ddof=1)/np.sqrt(len(g)),
        meanpv_over_meanic=g.se_mb.mean()/g.se_ic.mean(),
        oracle_over_ic=(g.se_oracle/g.se_ic).mean(), oracle_over_pv=(g.se_oracle/g.se_mb).mean()))
print(pd.DataFrame(rows).round(4).to_string(index=False))
import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
from tests.studies import continuous_survival_law as law
eff={}
for code,cause in law.CAUSES.items():
    for t in law.TIMES[:2]:
        e=law.efficiency_sd(code,t)
        for k,v in e.items(): eff[(cause,t,k)]=v
print(list(e.keys()))
out=[]
for name, g in d.groupby("estimand", sort=False):
    t = 0.46 if "0.46" in name else 1.12
    cause = "cause1" if "cause1" in name else "cause2"
    key = "difference" if name.startswith("ate") else ("treated" if "treated," in name else "control")
    es = eff[(cause,t,key)]/np.sqrt(1000)
    out.append(dict(estimand=name[:40], sd_eff=g.estimate.std(ddof=1)/es, ic_eff=g.se_ic.mean()/es,
                    pv_eff=g.se_mb.mean()/es, oracle_eff=g.se_oracle.mean()/es))
print(pd.DataFrame(out).round(3).to_string(index=False))
