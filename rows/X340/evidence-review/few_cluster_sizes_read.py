"""few_cluster_read.py FOLDER: pools the files of few_cluster_cost.py and counts, over every estimate at or above its
committed interval floor, the readings that lose more than 5% of their draws (lower 95% limit), and those that also cover
.925 or more, which is the stop condition of the plan."""
import sys
import glob, pandas as pd
from scipy.stats import beta, binom
from cleverly import _inference_status as I
F={(f,p.nodes,str(p.levels),p.censoring,p.outcome,k):v for (f,p,k),v in I.LONGITUDINAL_ESTIMAND_FLOORS.items()}
T=pd.concat(pd.read_parquet(f) for f in glob.glob(sys.argv[1] + '/*.parquet')); print('lost',T.groupby(['design','J','sizes']).lost.max().tolist())
for lab,v,c in [('ratio','rev14',0),('rev14','rev14',.65),('plain','plain',.65),('caps','caps',.65),('conc','conc',.65),('full','full',.65)]:
    out=[]; stop=0; red=0; pooled=[]
    for key,g in T.groupby(['design','J','sizes','fit','kind','name']):
        dn=key[0].split('_'); fl=[x for k,x in F.items() if k[0]==key[3] and k[1]==int(dn[0][1:]) and k[2]==dn[1][1:] and k[3][:4]==dn[2][:4] and k[4]==dn[3] and k[5]==key[4]]
        if not fl or min(fl)>key[1]: continue
        now=g['clip']<=.05; w=now&(g.R<.95)&(g.R>0)&(g[v]>=c); k=int(w.sum()); n=len(g); lo=beta.ppf(.025,k,n-k+1) if k else 0; cv=g[w]['cov'].mean() if k else 0
        out.append(k/n); stop+=(lo>.05 and cv>=.925); 
        if lo>.05: pooled.append(f"{key[0]}/{key[1]}/{key[3][6:]}/{key[5]}:{k/n:.3f}({cv:.3f})")
    print(lab,c,'keys',len(out),'max loss %.3f mean %.3f'%(max(out),sum(out)/len(out)),'keys over .05:',len(pooled),'meet stop:',stop, pooled if len(pooled)<8 else '')
print('chance of 5 or fewer losses in 100 draws at a true .07:', binom.cdf(5,100,.07))
A=T[(T['clip']<=.05)&(T.R<.95)&(T.R>0)]
for v in ('rev14','plain','conc','full'): print('added by',v,(A[v]<.65).mean().round(3),'coverage',A[A[v]<.65]['cov'].mean().round(4))
