import glob,sys,pandas as pd
from scipy.stats import beta
from cleverly import _inference_status as I
from tests.studies import few_cluster_longitudinal_designs as S
from cleverly.longitudinal._estimand_kinds import panel_design
D=pd.concat([pd.read_parquet(f) for f in glob.glob(sys.argv[1]+'/*.parquet')])
F={(fam,p.nodes,str(p.levels),p.censoring,p.outcome,k):v for (fam,p,k),v in I.LONGITUDINAL_ESTIMAND_FLOORS.items()}
for _f,_d,_k,_o in (('ltmle_in_sample','none','stochastic_mean',10),('ltmle_in_sample','censored','stochastic_mean',39),('ltmle_cross_fitted','none','stochastic_mean',14)): F[(_f,3,'3',_d,'end',_k)]=_o
def fl(dn,fam,kind):
    a,b,c,o=dn.split('_')
    m=[v for k,v in F.items() if k[0]==fam and k[1]==int(a[1:]) and ((b[1:]=='c' and not k[2].isdigit()) or k[2]==b[1:]) and k[3][:4]==c[:4] and k[4]==o and k[5]==kind]
    return min(m) if m else None
out=[]
for (dn,J,size,fam,nm,kind,comp),g in D.groupby(['design','J','size','family','name','kind','composed']):
    f=fl(dn,fam,kind); g=g.assign(R1=(g.R<.95)&(g['clip']<=.05)); k=int(g.new.sum()); n=len(g)
    out.append((dn,J,size[:5],fam[6:],nm,kind,comp,f,n,g.R1.mean(),g.new.mean(),beta.ppf(.05,k,n-k+1) if k else 0.,g[g.new==1]['cov'].mean(),(g.status!='influence_curve').mean()))
o=pd.DataFrame(out,columns='design J size fam name kind comp floor n ratio new low cov_new withheld'.split())
print('readings',len(o),'no floor',o.floor.isna().sum(),'draws',o.n.min(),o.n.max())
c=o[o.J>=o.floor]; print('at/above floor',len(c),'ratio>.05',(c.ratio>.05).sum(),'new>.01',(c.new>.0101).sum(),'new>.05',(c.new>.05).sum())
pd.set_option('display.width',260,'display.max_colwidth',60); print(c[c.new>.0101].sort_values('new',ascending=False).round(3).to_string(index=False))
c[c.new>.0101][['design','J','size','fam']].drop_duplicates().to_csv('/tmp/ev/again_old.csv',index=False)
