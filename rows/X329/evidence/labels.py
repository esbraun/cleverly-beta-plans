import os,sys,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore"); sys.path[:0]=[os.getcwd(),"/tmp"]
import numpy as np, pandas as pd, cleverly.estimators.tmle, cleverly.estimators
T=sys.modules[cleverly.estimators.TMLE.__module__]
from multiprocessing import Pool
from tests.studies import _learned_rule_ovb_limits_law as law, learned_rule_ovb_limits as lr, learned_rule_ovb_limits_properties as lrp
from cleverly.inference.influence import arm_variance_share as S
K={}
for k in lrp._payloads(lr.STUDY,None): K.setdefault(k[0][1],[]).append(k)
rec=[]
orig=T.composition_count
def cc(nuisance,data,config,*,variance=None,divisor=None,rows=None,arms=None):
    out=orig(nuisance,data,config,variance=variance,divisor=divisor,rows=rows,arms=arms)
    # pooled block over the same rows
    if rows is not None and nuisance.regimes is not None:
        g=T.__dict__['_arm_leverage_base'](nuisance,config,variance); a=np.asarray(data.treatment,float)
        den=np.ones(data.n)
        for c in data.arm_codes:
            m=a==c; j=nuisance.propensity.column_for(c); den[m]=g[m,j]
            if divisor is not None: den[m]*= (divisor[m] if divisor.ndim==1 else divisor[m,j])
        w=np.asarray(data.weights,float)/den; fol=np.asarray(rows)
        n1=int((fol&(a==1)).sum())
        q=w[fol]**2; share=float((w[fol&(a==1)]**2).sum()/q.sum())
        rec.append((out,float(S(w[fol])),n1,int(fol.sum()),share))
    return out
from cleverly.estimators._arm_leverage import _base_mechanism
T._arm_leverage_base=_base_mechanism; T.composition_count=cc
def one(j):
    s,i=j; key=K[s][i]; f=lrp._draw(key); rec.clear()
    fit=law.fit(s,f,key[0][6]); out=[]
    for x,p in enumerate(law.PARAMETERS[s]):
        e=law.result_of(fit,s,p)[p.name]; out.append(dict(cell=s,i=i,label=p.label,support=e.support.label,why=e.support.reason[:60],psi=e.psi,se=e.std_error,recs=str([tuple(round(v,3) for v in r) for r in rec])))
    return out
if __name__=="__main__":
    n=int(sys.argv[2]); cells=sys.argv[1].split(",")
    with Pool(4) as p:
        rows=[r for o in p.imap_unordered(one,[(s,i) for s in cells for i in range(n)],chunksize=10) for r in o]
    df=pd.DataFrame(rows); df.to_pickle(sys.argv[3]); print(df.groupby(["cell","label","support","why"]).size().to_string())
