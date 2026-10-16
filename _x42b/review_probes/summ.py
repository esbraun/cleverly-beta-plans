import pandas as pd, numpy as np, sys
d=pd.read_csv(sys.argv[1]); n=len(d); print("draws",n, "labels", d.label.value_counts().to_dict(), "warn", d.warn.fillna("").value_counts().to_dict())
print("time per draw mean %.2f"%d.t.mean())
for nm in ("y","r"):
  for lab in ("price_up","price_down"):
    p=d[f"{nm}_{lab}_psi"]; tr=d[f"{nm}_{lab}_truth"].iloc[0]; se=d[f"{nm}_{lab}_se"]
    print(nm,lab,"cov %d/%d"%(d[f"{nm}_{lab}_cov"].sum(),n),"bias %.4f (MCSE %.4f)"%(p.mean()-tr,p.std()/np.sqrt(n)),"SE/SD %.3f"%(se.mean()/p.std()), "mean %.4f SD %.4f"%(p.mean(),p.std()))
for lab in ("price_up","price_down"):
    tr=d[f"y_{lab}_truth"].iloc[0]; lt=d[f"y_{lab}_psi"]; a=d[f"adjL_{lab}"]; o=d[f"omitL_{lab}"]
    print(lab,"adj mean %.4f SD %.4f; omit mean %.4f SD %.4f"%(a.mean(),a.std(),o.mean(),o.std()))
    print("  adj further than LTMLE: %d; adj outside LTMLE CI: %d; omit outside: %d; adj between LTMLE and omit: %d"%(((a-tr).abs()>(lt-tr).abs()).sum(), ((a<d[f"y_{lab}_lo"])|(a>d[f"y_{lab}_hi"])).sum(), ((o<d[f"y_{lab}_lo"])|(o>d[f"y_{lab}_hi"])).sum(), (((a-lt)*(a-o))<0).sum()))
    print("  maxw mean %.1f SD %.1f; essr mean %.3f"%(d[f"maxw_{lab}"].mean(),d[f"maxw_{lab}"].std(),d[f"essr_{lab}"].mean()))
print("revenue down CI spans 0: %d"%((d.r_price_down_lo<0)&(d.r_price_down_hi>0)).sum())
print(d[d.seed==1000].T.to_string())
