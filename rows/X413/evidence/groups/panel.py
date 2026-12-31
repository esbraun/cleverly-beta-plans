"""The count on the committed longitudinal cells (few_cluster_longitudinal_designs): fires / coverage, beside the half-weight count."""
import csv,re,sys,numpy as np,pandas as pd
sys.path.insert(0,"/home/user/cleverly-tmle")
from tests.studies import clustered_panel_laws as L
from reach import I
ROOT="/home/user/cleverly-tmle/tests/canonical/few_cluster_longitudinal_designs/properties.csv"
def dec(c,g):
    v=c*c/g; i=np.argsort(-v); s=v[i].cumsum(); return g[i][:s.searchsorted(s[-1]/2)+1].sum()
def scan(c,g,n,se,q=.45,rho=1.):
    "c weight before the visit, g chance to follow; the SE of the rest is taken as the SE of the estimate times the share of v left"
    k=np.argsort(-c/g); c,g=c[k],g[k]; a=c.cumsum(); v=(c*c/g).cumsum(); m=rho*a*a/v; s=a/n
    rest=se*np.sqrt(np.maximum(1-v/v[-1],1e-12)); ok=m<=25
    if not ok.any(): return 0.
    return float((s[ok]/rest[ok]/np.exp(I(np.c_[m[ok],np.full(ok.sum(),q)]))).max())
def counts(f,D,r,cl):
    n=len(f); c=np.ones(n); m=np.inf; R=0.
    parts=[]; st=[]
    for t,a in enumerate(r.level,1):
        l=f["L"+str(t)].values if t>1 else 0
        g=np.asarray(L.treatment_probabilities(D,f.W2,l)[:,a],float)*np.ones(n); on=f["A"+str(t)].values==a
        if D.censoring=="censored": g=g*(1-L.censoring_probability(f.W1,l)); on=on&(f["C"+str(t)].values==1)
        z=c>0
        if t>1 and z.any(): st[-1]=(*st[-1],c[z].sum()/(c[z]/g[z]).sum())
        if z.sum()==0: return 0.,99.
        m=min(m,dec(c[z],g[z])); parts.append((c[z],g[z])); c=np.where(on,c/g,0); st.append((c,g))
    # variance of a binary outcome near .5: row part, and design effect 1 (independent rows) as the smallest honest SE
    se=np.sqrt(.25*(c*c).sum())/n if (c>0).any() else np.inf
    se=np.sqrt(.25*sum((cc*cc/g).sum() for cc,g in parts[-1:]))/n
    keep=[x[2] if len(x)>2 else 1. for x in st]; rho=[float(np.prod(keep[t:])) for t in range(len(parts))]
    return m,max(scan(cc,g,n,se,rho=w) for (cc,g),w in zip(parts,rho))
pat=r"(.+?)-(k\d_l[23]_(none|censored)_end)-(ey|ate)_regimen\[(never|always|middle|first)(?: vs (never|always))?\]__equal40__j(\d+)__t_reference"
rows=[]
with open(ROOT) as h:
    for a in csv.DictReader(h):
        x=re.fullmatch(pat,a["cell"])
        if not x: continue
        e,d,c,k,r,b,j=x.groups(); shown=(int(a["replicates"])-int(a["withheld_draws"]))/int(a["requested_draws"])
        if shown>=.98: rows.append((d,int(j),c,k,e,r,b or r,float(a["all_draw_coverage"])/shown))
p=pd.DataFrame(rows,columns="d j c k e r b cov".split()); V={}
for d,j in p[["d","j"]].drop_duplicates().itertuples(index=False):
    D=L.DESIGNS_BY_NAME[d]
    for i in range(8):
        f=L.draw(D,j,"equal40",950000+i)
        for r in L.regimens(D):
            if r.kind=="static": V.setdefault((d,j,r.name),[]).append(counts(f,D,r,j))
V={k:np.array(v) for k,v in V.items()}
p["half"]=[np.median(np.minimum(V[x.d,x.j,x.r][:,0],V[x.d,x.j,x.b][:,0])) for x in p.itertuples()]
p["reach"]=[np.median(np.maximum(V[x.d,x.j,x.r][:,1],V[x.d,x.j,x.b][:,1])) for x in p.itertuples()]
p.to_csv("panel.csv",index=False)
for (c,k),q in p.groupby(["c","k"]):
    bad=q["cov"]<.9; good=q["cov"]>=.94
    for nm,z in (("half20",q.half<20),("reach1",q.reach>1),("reach1|j<20",(q.reach>1)|(q.j<20)),("half10|reach",(q.half<10)|(q.reach>1)),("half10|reach|j<20",(q.half<10)|(q.reach>1)|(q.j<20))):
        print(c,k,nm,"bad caught",(z&bad).sum(),"/",bad.sum(),"good flagged",(z&good).sum(),"/",good.sum(),"lowest silent",round(q["cov"][~z].min(),3))
print(p[(p["cov"]<.9)].sort_values("reach").head(8).to_string())
