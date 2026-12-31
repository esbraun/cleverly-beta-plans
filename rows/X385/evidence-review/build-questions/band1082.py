import sys; sys.path[:0]=[sys.argv[1]]; sys.argv=['x']
import replay as R
from tests.studies.evidence import simultaneous as S
keep=[]
orig=S.joint_coverage_rows
def j(result,truth,names,**k):
    keep.append((result,truth,names,k)); return orig(result,truth,names,**k)
R.bands.joint_coverage_rows=j
for lab,i in (('survival_crossfit',1082),):
    key=next(k for k in R.bands._payloads() if k[0][:2]==(lab,i))
    out=R.pair(R.bands._fit_replication,key,R.bands._draw(key))
    print([ (r['cell'],r['estimate'],r['std_error'],r['covered']) for r in out['off']['rows']])
    print(out['on'].get('failure','')[:80],out['on']['flags'])
    a,b=keep
    for (res,tr,names,k) in keep:
        est={n:res[n] for n in names}
        print({n:(e.inference,tuple(round(x,4) for x in e.plugin_interval),e.supplies_inference) for n,e in est.items() if not e.supplies_inference})
        print('crit',res.simultaneous.critical_value,len(res.simultaneous.bands),'pointwise',S._pointwise_reading(est,tr,k['pointwise_critical']))
        print('band covers its members',all(lo<=tr[n]<=hi for n,(lo,hi) in res.simultaneous.bands.items()))
