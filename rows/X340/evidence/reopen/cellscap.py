# cells.py CELL N DRAWS SEEDTAG [bound]
import sys,warnings,numpy as np,pandas as pd,dataclasses; warnings.simplefilter('ignore')
sys.path.insert(0,'/tmp/ev'); from zlib_ import zstat
from cap import caps
from tests.studies import cumulative_bound_omission as S
name,n,reps,tag=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
c=S.CELLS[name]; c=dataclasses.replace(c,n=n)
for kv in sys.argv[5:]:
    k,v=kv.split('='); 
    c=dataclasses.replace(c,**({k:float(v)} if k=='bound' else {k:int(v)} if k=='folds' else {'parameters':{**c.parameters,k:float(v)}}))
rows=[]
for i in range(reps):
    fr=S.draw(c,i,'reopen-'+tag); seed=S._seeds('reopen-'+tag,name,i)[1]
    try:
        r=S.fit(c,fr,'bounded',seed); o=S.fit(c,fr,'open',seed)
    except Exception as e: continue
    K=caps(r)
    for est,nm in S._names(c).items():
        if nm not in K: raise SystemExit(nm)
        e=r.estimates[nm]; q=o.estimates[nm]
        cc=dataclasses.replace(c,estimate=est,role='clipped'); tr=S.truth(cc)
        rec=S.arm_record(cc,r); R,z,m=zstat(e.influence_curve,e.omitted_curve)
        lo,hi=q.plugin_interval
        rows.append(dict(i=i,cap=K[nm]['rms'],capmax=K[nm]['max'],mass=K[nm]['mass'],raw0=int(e.bound_ratio==0),est=est,R=e.bound_ratio,R2=R,z=z,m=m,clip=rec['clipped'],status=e.inference,cov=int(rec['low']<=tr<=rec['high']),open=int(lo<=tr<=hi)))
import os; os.makedirs('/tmp/ev/cap',exist_ok=True)
pd.DataFrame(rows).to_parquet('/tmp/ev/cap/'+'_'.join([name,str(n)]+sys.argv[5:]+[tag])+'.parquet')
