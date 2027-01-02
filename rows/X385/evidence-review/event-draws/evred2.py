import re
src=open("evred.py").read().split("for c in g[")[0]; exec(src)
import scipy.stats as st
for c in g["events"]:
    S=[s for (n,i) in g["parts"] if n==c for s in g["read"](c,i)]
    new=pd.DataFrame([r for s in S for r in s]); ref=history[history.cell==c]
    k=["replicate","horizon","arm"]; o=ref.set_index(k).sort_index(); n=new.set_index(k).sort_index()
    m=n.join(o[["covered","status"]].rename(columns={"covered":"was","status":"wstat"}))
    r=m.xs("rule",level="arm"); 
    for h,x in r.groupby("horizon"):
        w=x[x.withheld==1]
        print(c,h,"withheld",len(w),"statuses",w.status.value_counts().to_dict(),"recorded covers",int(w.was.sum()),round(w.was.mean(),3) if len(w) else "")
    keep=new[~new.replicate.isin([])]; shown=new[new.withheld==0]
    t=E.gate_table(shown,{c:0}); print(t[["cell","horizon","gate","observed","value","line","draws","verdict"]].to_string(index=False))
    print(sorted(set(ref.columns))[:40]) if c=="light" else None
