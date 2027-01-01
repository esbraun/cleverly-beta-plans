import cross as C,sys,numpy as np,pandas as pd
from unittest.mock import patch
from multiprocessing import Pool
S,R=C.S,C.R; import visits4; from simple import half,unit
box=[]
class T(S.LTMLE):
    def fit(self,d,**k): box.append(d); return super().fit(d,**k)
def run(z):
    law,i=z; cap={}; o=R.overlap_cautions; lim={}; l=R.limit_caution
    def rec(w,f,s,sh=None): cap[w]=(f,s); return o(w,f,s,sh)
    def b(w,v): lim[w]=v; return l(w,v)
    box.clear()
    with patch.object(R,"overlap_cautions",rec),patch.object(R,"limit_caution",b),patch.object(S,"LTMLE",T): r=S.fit(law,[993,sum(map(ord,law)),i])
    d=box[0]; n=len(d); out=[]
    for name,e in r.estimates.items():
        if not name.startswith("ey"): continue
        lab=name.split("[")[1][:-1]; th=[v for w,v in cap.items() if w==name or w.startswith(name+", ")]; D=np.asarray(e.influence_curve); t=(min(v[0] for v in th),max(v[1] for v in th)) if th else (np.nan,)*2
        if law in("level","rule"):
            K=3 if law=="level" else 2; g=pd.crosstab(d.X,d.A,normalize="index").reindex(columns=range(K),fill_value=0).values[d.X.values]
            p=np.tile([.5,.3,.2],(n,1)) if lab=="level" else np.c_[1.-d.X,1.*d.X] if lab=="rule" else np.eye(K)[np.zeros(n,int)]
            k=p.ravel()>0; c=(p/np.clip(g,1e-4,1)).ravel()[k]; m=(half(c,g.ravel()[k]),unit(c,g.ravel()[k],p.ravel()[k],1.,np.sqrt((D**2).sum())))
        else: m=visits4.counts(r,lab,D,d,n)
        out.append((law,lab,*t,*m,lim.get(name),bool([c for c in e.cautions if c.code=="poor_overlap"]),[c.code for c in e.cautions if c.code!="poor_overlap"]))
    return out
if __name__=="__main__":
    with Pool(4) as p: o=pd.DataFrame([x for y in p.map(run,[(l,i) for l in [*S.KINDS["several"],"level","rule"] for i in range(int(sys.argv[1]))]) for x in y],columns="law arm th tu mh mu lim fire codes".split())
    o["dh"]=(o.th/o.mh-1).abs(); o["du"]=(o.tu/o.mu-1).abs(); o["differ"]=o.fire!=((o.mh<12)|(o.mu>1)); print(o.groupby(["law","arm"],sort=False)[["dh","du","differ","fire","lim"]].agg({"dh":"max","du":"max","differ":"mean","fire":"mean","lim":"median"}).round(5).to_string()); print(o.explode("codes").codes.value_counts())
