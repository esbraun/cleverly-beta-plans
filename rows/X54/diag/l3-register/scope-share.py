import os,sys,warnings; os.environ['OMP_NUM_THREADS']='1'; sys.path.insert(0,'.'); warnings.simplefilter('ignore')
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from tests.studies import few_cluster_longitudinal_msm as m, clustered_panel_laws as law
def one(a):
    n,j,s=a; D=law.DESIGNS_BY_NAME[n]; c=dict(law.columns(D)); y=c.pop('outcome')
    if D.continuous: c['continuous_treatment']=list(c['treatment'])
    try: r=m.subject(D,j,'ltmle_in_sample_estimated_identity').fit(law.draw(D,j,'equal40' if s%2 else 'unequal40',9000+s),outcome=y,id=law.ID,**c)
    except Exception as e: return n,j,'lost'
    return n,j,(sorted(set(r.estimand_floor_reasons.values())) or ['in'])[0]
if __name__=='__main__':
    T=[(d.name,j,s) for d in law.DESIGNS for j in (6,9,12,39) for s in range(12)]
    with ProcessPoolExecutor(4) as e: R=pd.DataFrame(list(e.map(one,T,chunksize=4)),columns=['d','j','r'])
    print(R.groupby('j').r.value_counts().unstack()); print(R[R.j==39].groupby('d').r.value_counts().unstack().to_string())
