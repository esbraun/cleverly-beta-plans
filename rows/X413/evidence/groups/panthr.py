import pandas as pd,numpy as np
s=open("panel.py").read().split("pat=r")[0]; exec(s.split('if __name__')[0])
B=sys.argv[1]; rows=[]
with open(ROOT) as h:
    for a in csv.DictReader(h):
        x=re.fullmatch(r"(.+?)-(k\d_l[23]_(none|censored)_end)-(ey|ate)_regimen\[(never|always|middle|first)(?: vs (never|always))?\]__"+B+r"__j(\d+)__t_reference",a["cell"])
        if not x: continue
        e,d,c,k,r,b,j=x.groups(); shown=(int(a["replicates"])-int(a["withheld_draws"]))/int(a["requested_draws"])
        if shown>=.98: rows.append((d,int(j),c,k,e,r,b or r,float(a["all_draw_coverage"])/shown,int(a["requested_draws"])))
p=pd.DataFrame(rows,columns="d j c k e r b cov N".split()); V={}
for d,j in p[["d","j"]].drop_duplicates().itertuples(index=False):
    D=L.DESIGNS_BY_NAME[d]
    for i in range(6):
        f=L.draw(D,j,B,970000+i)
        for r in L.regimens(D):
            if r.kind=="static": V.setdefault((d,j,r.name),[]).append(counts(f,D,r,j))
V={k:np.array(v) for k,v in V.items()}
p["h"]=[np.median(np.minimum(V[x.d,x.j,x.r][:,0],V[x.d,x.j,x.b][:,0])) for x in p.itertuples()]
p["r2"]=[np.median(np.maximum(V[x.d,x.j,x.r][:,1],V[x.d,x.j,x.b][:,1])) for x in p.itertuples()]
p.to_csv("panel-"+B+".csv",index=False); bad=p["cov"]<.9; good=p["cov"]>=.94
# 'reach' in panel is computed with each mean's own SE already
for k in("ey","ate"):
    for h in (10,12,15,20):
        z=(p.h<h)|(p.r2>1); w=p.k==k
        print(k,h,"bad caught",(z&bad&w).sum(),(bad&w).sum(),"good flagged",(z&good&w).sum(),(good&w).sum(),"lowest silent",round(p["cov"][w&~z].min(),3))

z=(p.h<12)|(p.r2>1); q=p[~z&(p["cov"]<.92)]; print(p.N.unique()); print(p.groupby("j").apply(lambda x:pd.Series(dict(n=len(x),flag=((x.h<12)|(x.r2>1)).mean(),low=x["cov"][~((x.h<12)|(x.r2>1))].min(),mean_silent=x["cov"][~((x.h<12)|(x.r2>1))].mean())),include_groups=False).round(3).to_string()); print(q.groupby(["k","e"]).size().to_string())
