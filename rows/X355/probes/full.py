import pandas as pd, glob, re
t=[re.match(r"(k3\S+) (\S+) J (\d+) draws (\S+) empty (\d+)",l) for f in glob.glob("f_none*.txt") for l in open(f)]
e=pd.DataFrame([m.groups() for m in t if m],columns="design sizes J draws empty".split()); e["empty"]=e["empty"].astype(int); print(e.groupby(["design","sizes"]).agg(chunks=("draws","size"),empty=("empty","sum")))
print("errors",[l for f in glob.glob("f_none*.txt") for l in open(f) if "errors {}" not in l and l.startswith("k3")][:3])
x=pd.concat([pd.read_csv(f) for f in glob.glob("f_none*.csv") if len(open(f).read())>200]); x["shown"]=x.shown.astype(str).eq("True"); w=x[x.B>=.5]
g=w.groupby(["design","sizes","fit","route"]).agg(draws=("draw","nunique"),maxB=("B","max")); g["newly"]=w[w.shown].groupby(["design","sizes","fit","route"]).draw.nunique(); print(g.fillna(0).round(2).to_string())
m=w[w.route=="mean"].groupby(["design","sizes","fit","est"]).agg(flag=("draw","nunique"),new=("shown","sum")); print(m.to_string())
P="/home/user/cleverly-tmle/tests/canonical/few_cluster_longitudinal_designs/"; p=pd.read_csv(P+"properties.csv",low_memory=False); p=p[p.role=="positive"]; p["stem"]=p.cell.str.rsplit("__",n=1).str[0]; p=p.set_index("stem")
import sys; sys.argv=["x"]; src=open("cushion.py").read(); ns={}; exec(src.split("P=")[0],ns); cp=ns["cp"]; from scipy.stats import norm
n0=w[w.shown].groupby(["fit","design","est","sizes"]).draw.nunique()
for (f,d,es,s),k in n0.items():
    st=f"{f}-{d}-{es}__{s}__j16"
    if st in p.index and str(p.loc[st,"passed"])=="True":
        r=p.loc[st]; n=int(r.requested_draws); h=round(r.all_draw_coverage*n); k2=w[w.shown&(w.fit==f)&(w.design==d)&(w.est==es)&(w.sizes==s)&(w.draw<n)].draw.nunique(); z_=2.584 if n==8000 else 3.89; print("PASSED CELL",st,"n",n,"new",k2,"coverage",r.all_draw_coverage,"->",round((h-k2)/n,4),"lower end",round(cp(h,n,1-2*norm.sf(z_))[0],4),"->",round(cp(h-k2,n,1-2*norm.sf(z_))[0],4))
