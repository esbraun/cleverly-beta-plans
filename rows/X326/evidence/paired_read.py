import glob, sys, numpy as np, pandas as pd
from scipy import stats
z=stats.norm.ppf(.995)
GATES={"covered":"[.92,.98]","covered_975":"lower end >= .955","covered_850":"upper end < .92","covered_995":"lower end > .98"}
def load(ph):
    new=pd.concat([pd.read_parquet(p) for p in sorted(glob.glob(f"/tmp/probe/{ph}.parquet")+glob.glob(f"/tmp/probe/{ph}-more.parquet"))]); new=new[new["mean"]==1]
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
            # Three parts: the committed coverage (99% normal), and the shares of gains and of losses
            # (99% exact, so that few or no changes do not read as certainty). MOVER combines them. The
            # covariance of coverage and change is never positive (plan section 5), so leaving it out is wide.
            up=int((dif>0).sum()); down=int((dif<0).sum()); q=.005
            low=lambda k: k/D-(stats.beta.ppf(q,k,D-k+1) if k else 0.); high=lambda k: (stats.beta.ppf(1-q,k+1,D-k) if k<D else 1.)-k/D
            if np.isnan(c): continue
            h0=z*np.sqrt(c*(1-c)/N); e=c+dif.mean()
            lo=e-np.sqrt(h0**2+low(up)**2+high(down)**2); hi=e+np.sqrt(h0**2+high(up)**2+low(down)**2)
            role=x["role"].iloc[0] if "role" in x else "primary"
            gate=GATES.get(f,"") if role in ("positive","primary") else ""
            if gate=="[.92,.98]": inside=.92<=lo and hi<=.98
            elif gate: inside={"covered_975":lo>=.955,"covered_850":hi<.92,"covered_995":lo>.98}[f]
            else: inside=""
            out.append((k[1] if not prim else "_".join(k),role,f,N,D,int((dif>0).sum()),int((dif<0).sum()),gate,inside,round(c,4),round(dif.mean(),4),round(e,4),round(lo,5),round(hi,5)))
    return pd.DataFrame(out,columns="cell role flag N D gained lost gate inside old change new lo hi".split())
if __name__=="__main__":
    pd.set_option("display.width",200)
    for ph in sys.argv[1:]:
        r=read(ph); r.to_csv(f"/tmp/probe/read-{ph}.csv",index=False); print(r.to_string(index=False))
