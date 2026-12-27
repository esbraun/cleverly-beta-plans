import json,glob,numpy as np
# pooled over the sims: rows with no follower event by t, rule only; and equality off==drop elsewhere
import pandas as pd
R=[]
for f in glob.glob("d_*_*.txt")+glob.glob("s_*.txt"):
    for l in open(f):
        if l.startswith("{"):
            q=json.loads(l)
            if "err" in q: continue
            q["f"]=f; R.append(q)
d=pd.DataFrame(R); d["tot"]=d.ev.map(lambda e:np.array(e).sum()); d["cov"]=(d.lo<=d.tr)&(d.tr<=d.hi)
for law in ("s_rare","s_lev","d_rare","d_early"):
    z=d[d.f.str.startswith(law)&(d.p=="rule")&(d.tot==0)&(d.m=="off")]; print(law,len(z),"cov",z["cov"].sum(),"withheld",z.lo.isna().sum())
x=d[d.f.str.startswith("d_")]; a=x[x.m=="off"].set_index(["f","s","p","t"]); b=x[x.m=="drop"].set_index(["f","s","p","t"]); j=a.join(b,lsuffix="_o",rsuffix="_d",how="inner"); k=j[j.tot_o>0]
print("other fits",len(k),"max|dpsi|/se",((k.psi_o-k.psi_d).abs()/k.se_o).max(),"max rel se",((k.se_o-k.se_d).abs()/k.se_o).max(), "exact",(k.psi_o==k.psi_d).mean())
c=j[(j.tot_o==0)&(j.index.get_level_values("p")=="ctl")]; print("ctl beside",len(c),"mean |dpsi|/se",((c.psi_o-c.psi_d).abs()/c.se_o).mean(),((c.psi_o-c.psi_d).abs()/c.se_o).max(),"conv",c.conv_o.mean(),c.conv_d.mean())
z=x[(x.m=="off")&(x.p=="rule")&(x.tot==0)&x.f.str.contains("early")]; print(z.assign(w=z.hi-z.lo,wh=z.lo.isna())[["psi","w","se","wh"]].describe().round(4).to_string())
