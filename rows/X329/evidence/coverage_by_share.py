"""Coverage of a learned rule's value by the share of rows its rule sends to the less used arm, on every property draw of
S4 or S5 of learned-rule-ovb-limits. Usage: coverage_by_share.py S5 START STOP JOBS [pickled ids]"""
import os,sys,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore"); sys.path[:0]=[os.getcwd()]
import numpy as np,pandas as pd
from multiprocessing import Pool
from cleverly._support import RULE_CONDITIONS,rule_conditions
from tests.studies import _learned_rule_ovb_limits_law as law, learned_rule_ovb_limits as lr, learned_rule_ovb_limits_properties as lrp
C=sys.argv[1]; K=[k for k in lrp._payloads(lr.STUDY,None) if k[0][1]==C]
def one(i):
    k=K[i]; f=law.fit(C,lrp._draw(k),k[0][6]); out=[]
    for p in law.PARAMETERS[C]:
        r=law.result_of(f,C,p); x=r[p.name]; v=np.asarray(r.nuisance.regimes.values,float)[:,:,0]; m=np.ones(len(v),bool) if p.stratum is None else np.array([f'S={p.stratum}'==r.data.stratum_label(int(c)) for c in r.data.strata])
        out.append(dict(i=i,label=str(x.support.label),cond=''.join(RULE_CONDITIONS[t][:7] for t in rule_conditions(x.support.reason)),lab=p.label,share=round(1-v[m].mean(0).max(),9),psi=x.psi,se=x.std_error,lo=x.ci[0],hi=x.ci[1],theta=law.parameter_truth(C,p,law.split_rules(C,f,p.level)).value))
    return out
if __name__=="__main__":
    a,b=int(sys.argv[2]),int(sys.argv[3]); ids=pd.read_pickle(sys.argv[5]).tolist() if len(sys.argv)>5 else range(a,b)
    with Pool(int(sys.argv[4])) as q: d=pd.DataFrame([r for o in q.imap_unordered(one,ids,chunksize=5) for r in o])
    d.to_pickle(f"/tmp/share2_{C}.pkl"); d["z"]=(d.psi-d.theta)/d.se
    print(d.groupby(['lab','label','cond']).size().to_string())
    for lab,g in d.groupby("lab"):
        for n,h in (("0",g[g.share==0]),("(0,.05]",g[(g.share>0)&(g.share<=.05)]),("(.05,.1]",g[(g.share>.05)&(g.share<=.1)]),(">.1",g[g.share>.1])):
            if len(h): print(C,lab,n,len(h),"covered",int(((h.lo<=h.theta)&(h.theta<=h.hi)).sum()),round(((h.lo<=h.theta)&(h.theta<=h.hi)).mean(),4),"meanz",round(h.z.mean(),2),"high",int((h.lo>h.theta).sum()))
