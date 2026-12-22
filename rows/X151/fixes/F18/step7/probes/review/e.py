import pickle,os,numpy as np
import tests.studies.sparse_arm_support as T
from ir_c import job
from multiprocessing import Pool
S=os.environ['S']
d=pickle.load(open(f'{S}/ir/d.pkl','rb'))
jobs=[]
r=d['C4']; m=np.where(r['c_lab'][:,1]>=20)[0]; jobs+=[('C4',int(i)) for i in m]
for c in('W','W0.02','W0.16'): jobs+=[(c,int(i)) for i in np.argsort(d[c]['c_fac'].min(1))[:40]]
with Pool(3) as P: res=P.map(job,jobs)
from collections import defaultdict
o=defaultdict(lambda:[0]*6+[9])
for c,rep,out in res:
    F=T.BY_NAME[c].floor('ate')
    for e,(row,q,nd) in out.items():
        x=o[c,e]; j=T.BY_NAME[c].estimands.index(e)
        conc=any(a[0]<.5 for a in q); x[0]+=1; x[1]+=row['c_lab']>=F; x[2]+=conc; x[3]+=((row['c_lab']<F) or conc)==(row['lab']==1); x[4]+=abs(row['lo']-d[c]['lo'][rep,j])<1e-9; x[5]+=conc and row['c_fac']>=2; x[6]=min(x[6],min(a[0] for a in q if row['c_lab']>=F) if row['c_lab']>=F else 9)
for k,v in o.items(): print(k,'n,above,conc,rule==lab,repro,conc&cfac>=2,min(1-2A+B) above:',v)
rng=np.random.default_rng(0); bad=0;half=0;nc=0
from cleverly.inference.influence import arm_leverage
for _ in range(200000):
    n=rng.integers(1,7); h=np.exp(rng.normal(0,2,n)); w=np.exp(rng.normal(0,2,n)); a=arm_leverage(h,w)
    if a.concentrated:
        nc+=1; bad+=a.count>=2; l=w*h*h; half+=(l/l.sum()).max()<=.5
print('random conc',nc,'with c_S>=2',bad,'with max leverage share<=1/2',half)
