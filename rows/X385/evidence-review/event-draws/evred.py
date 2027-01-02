import sys; sys.argv=["x","none"]
src=open("last.py").read().split('if __name__')[0]
g={"__file__":"last.py","__name__":"m"}; exec(compile(src,"last","exec"),g)
import pandas as pd,numpy as np
E,C,P=g["E"],g["C"],g["P"]
history=P.fit_records(pd.read_parquet(C.STUDY.artifacts/"property-replicates.parquet"))
for c in g["events"]:
    b=g["jobs"][c][1]; S=[s for (n,i) in g["parts"] if n==c for s in g["read"](c,i)]; assert len(S)==b
    new=pd.DataFrame([r for s in S for r in s]); ref=history[history.cell==c]
    miss={j for j,s in enumerate(S) if not s}; assert miss==set(range(b))-set(ref.replicate)
    k=["replicate","horizon","arm"]; o=ref.set_index(k).sort_index(); n=new.set_index(k).sort_index()
    assert n.index.is_unique and n.index.equals(o.index) and not n.status_moved.any()
    for col in ("estimate","std_error"):
        x,y=n[col].to_numpy(float),o[col].to_numpy(float); d=~((x==y)|(np.isnan(x)&np.isnan(y)))
        r=np.nanmax(np.abs(x[d]/y[d]-1)) if d.any() else 0
        print(c,col,"changed",int(d.sum()),"of",len(x),"max rel",r)
    assert not n.loc[n.withheld==1,"covered"].any()
    print(c,"failed fits",len(miss),"withheld",n.withheld.groupby(["horizon","arm"]).sum().to_dict())
    was=E.gate_table(ref)
    for lost in (0,len(miss)):
        t=E.gate_table(new,{c:lost}); bad=t[t.verdict!="pass"]
        print(c,"lost",lost,"gates",len(t),"not pass",len(bad)); 
        if len(bad): print(bad.to_string())
    print("before",len(was),"not pass",(was.verdict!="pass").sum())
