import pandas as pd, numpy as np, glob
for arm in ["p4","p4_sdr","p5_sdr","p1"]:
    d=pd.concat(pd.read_csv(f) for f in sorted(glob.glob(f"/home/claude/x40-pilots/s1-calibration/pilot__{arm}/*.csv.gz")))
    d=d[d.role=="positive"]
    e,s,t=d.estimate.values,d.std_error.values,d.truth.iloc[0]
    sd=e.std(ddof=1)
    print(arm,len(d),"truth",round(t,5),"mean",round(e.mean(),5),"SD",round(sd,5),"meanSE",round(s.mean(),5),"rmsSE",round(np.sqrt((s**2).mean()),5),"ratio",round(s.mean()/sd,3),"cov",d.covered.mean())
    print("  SE quantiles",np.round(np.quantile(s,[0,.01,.1,.5,.9,.99,1]),4))
    z=(e-t)/s; print("  z sd",round(z.std(),3),"|z|>1.96 frac",round((abs(z)>1.96).mean(),3), "corr(|err|,SE)",round(np.corrcoef(abs(e-t),s)[0,1],3))
    print("  est quantiles",np.round(np.quantile(e-t,[0,.01,.1,.5,.9,.99,1]),4))
    print("  cols", sorted(set(d.cell)))
