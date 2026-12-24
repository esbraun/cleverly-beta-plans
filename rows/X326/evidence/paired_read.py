import sys, numpy as np, pandas as pd
from scipy import stats
z=stats.norm.ppf(.995)
def load(ph):
    new=pd.read_parquet(f"/tmp/probe/{ph}.parquet"); new=new[new["mean"]==1]
    d="learned_rule_ovb_limits" if ph.startswith("lr") else "ovb_limit_default_level"
    prim=ph.endswith("primary"); old=pd.read_parquet(f"tests/canonical/{d}/{'replicates' if prim else 'property-replicates'}.parquet")
    keys=["scenario","estimand","replicate"] if prim else ["property","cell","replicate"]
    return new,old,keys,prim
def read(ph):
    new,old,keys,prim=load(ph)
    m=new.merge(old,on=keys,suffixes=("","_o"),how="left"); 
    for c in ("estimate","std_error"): print(ph,c,"replay max diff",float((m[c]-m[c+"_o"]).abs().max()))
    flags=["covered","covered_975","covered_850","covered_995"] if ph=="d-prop" else ["covered"]+(["limit_covers"] if ph=="lr-prop" else [])
    out=[]
    if ph=="lr-prop":
        m=m[m.property.isin(["interval_calibration"])|m.cell.str.endswith("__declared")]
    g=keys[:2]
    for k,x in m.groupby(g,observed=True):
        o=old[(old[g[0]]==k[0])&(old[g[1]]==k[1])]
        if "withheld" in o: o=o[o.withheld==0]; x=x[(x.withheld==0)&(x.withheld_o==0)]
        for f in flags:
            c=o[f].mean(); N=len(o); dif=(x[f]-x[f+"_o"]).astype(float); D=len(dif)
            # discordant share, floored at one draw so that no change does not read as certainty
            var=max(dif.var(ddof=1),1/D)/D+c*(1-c)/N; h=z*np.sqrt(var); e=c+dif.mean()
            out.append((k[1] if not prim else "_".join(k),x["role"].iloc[0] if "role" in x else "primary",f,N,D,round(c,4),round(dif.mean(),4),round(e,4),round(e-h,4),round(e+h,4)))
    return pd.DataFrame(out,columns="cell role flag N D old change new lo hi".split())
if __name__=="__main__":
    pd.set_option("display.width",200)
    for ph in sys.argv[1:]:
        r=read(ph); r.to_csv(f"/tmp/probe/read-{ph}.csv",index=False); print(r.to_string(index=False))
