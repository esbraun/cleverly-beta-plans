"""Newly withheld draws of each key of the few-cluster study at or above its committed floor."""
import glob,pandas as pd,sys
from scipy.stats import beta
from cleverly import _inference_status as I
from tests.studies import few_cluster_longitudinal_designs as S
F={}
for (fam,pd_,kind),v in I.LONGITUDINAL_ESTIMAND_FLOORS.items(): F[(fam,pd_.nodes,pd_.levels,pd_.censoring,pd_.outcome,kind)]=v
D=pd.concat([pd.read_parquet(f) for f in glob.glob('/tmp/ev/replay/*.parquet')]); out=[]; miss=set()
for (dn,J,size,fam,kind),g in D.groupby(['design','J','size','family','kind']):
    a,b,c,o=dn.split('_'); lev={'2':2,'3':3,'c':None}[b[1:]]
    m=[v for k,v in F.items() if k[0]==fam and k[1]==int(a[1:]) and str(k[2])[:1]==(b[1:] if b[1:]!='c' else str(k[2])[:1]) and (b[1:]=='c')==(not str(k[2]).isdigit()) and k[3][:4]==c[:4] and k[4]==o and k[5]==kind]
    if not m: miss.add((dn,fam,kind)); continue
    fl=min(m); sh=g['clip']<=.05
    for nm,w in (('R',(g.R<.95)&(g.R>0)&sh),('R12',(g.R<.95)&(g.R>0)&sh&(g.cap>=.65))):
        if nm=='R': r=w.mean(); continue
        k=int(w.sum()); n=len(g); nd=g.i.nunique()
        out.append((dn,J,size[:5],fam[6:],kind,fl,n,nd,r,k/n,beta.ppf(.025,k,n-k+1) if k else 0,g[w]['cov'].mean() if k else float('nan'),(g['cov']*sh).mean(),(g['cov']*sh*~w).mean(),((g.R==0)&(g.cap>=.65)&sh).mean()))
o=pd.DataFrame(out,columns='design J size fam kind floor n draws R new low cov cov5 cov12 zero'.split()); c=o[o.J>=o.floor]
print('unmatched',len(miss),list(miss)[:5]); print('keys x J',len(o),'at or above floor',len(c),'R newly > .05:',(c.R>.05).sum(),'rev12 newly >0:',(c.new>0).sum(),'>.05',(c.new>.05).sum())
print(c[(c.new>.02)|(c.zero>.02)].sort_values('new',ascending=False).round(3).to_string(index=False))
