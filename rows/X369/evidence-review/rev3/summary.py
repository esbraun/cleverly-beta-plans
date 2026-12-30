from pathlib import Path
import sys,numpy as np
sys.stdout=open('scratch/summary.txt','w',newline='\n')
def lines(v):return [a.split() for a in Path('scratch/mixed-'+v+'.txt').read_text().splitlines()]
main=lines('main');patch=lines('patch')
for c in ('True','False'):
 rows=[(m,p) for m,p in zip(main,patch,strict=True) if m[1]==c]
 assert all(m[:4]==p[:4] for m,p in rows)
 lost=[(m,p) for m,p in rows if 'plugin' not in m[4] and 'plugin' in p[4]]
 print(c,len(rows),'main intervals',sum('plugin' not in m[4] for m,p in rows),'lost',len(lost),'one',sum(m[2]=='1' for m,p in lost))
 if c=='True':print('equal',sum(m[4]==p[5] and p[6]=='True' for m,p in lost),'max',max(float(m[3]) for m,p in lost))
root=Path('plans/rows/X369/probes/library-ties')
for j in [30,100]:
 from scipy.stats import t
 def covers(v):
    a=np.vstack([np.loadtxt(root/f'{v}-tie-{j}-{k}.txt') for k in (36900,36901)])
    return (abs(a[:,0])<a[:,3]*np.where(a[:,1]>0,t.ppf(.975,np.maximum(a[:,1],1)),1.95996))*1.
 x,y=covers('main'),covers('held')
 print(j,x.mean(),y.mean(),(x-y).mean(),(x-y).std()/len(x)**.5)
