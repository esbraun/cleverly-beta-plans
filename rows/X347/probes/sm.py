import pandas as pd,sys,json,glob,numpy as np
for f in sys.argv[1:]:
    d=pd.DataFrame([json.loads(l) for l in open(f) if l.startswith("{")])
    if "err" in d: print(f,"errors",d[d.err.notna()].groupby("m").size().to_dict()); d=d[d.psi.notna()]
    d["cov"]=np.where(d.lo.isna(),np.nan,(d.lo<=d.tr)&(d.tr<=d.hi)); d["w"]=d.hi-d.lo
    tot=d.ev.map(lambda e:np.array(e).sum()); lev=d.ev.map(lambda e:(np.array(e).sum(0)==0).any())
    cellempty=d.ev.map(lambda e:(np.array(e)==0).any())
    d["case"]=np.select([tot==0,lev,cellempty],["0 none","1 level","2 node"],"3 full")
    d["err"]=d.psi-d.tr
    print(f); print(d.groupby(["p","t","case","m"]).agg(n=("cov","size"),wh=("cov",lambda v:v.isna().sum()),cov=("cov","mean"),w=("w","mean"),se=("se","mean"),bias=("err","mean"),sd=("psi","std"),conv=("conv","mean")).round(4).to_string())
