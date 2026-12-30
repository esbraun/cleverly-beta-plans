"""Paired reading of the two parity records and of hte3_ep. argv: arm out what part parts"""
import sys,json,os,warnings,time; warnings.filterwarnings('ignore')
import numpy as np, importlib.util as iu, math
arm,out,what,part,parts=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
src=open('/tmp/x337p/reach.py').read(); ns={}
exec(src[src.index('import argparse'):src.index('from tests.diagnostics')]+src[src.index('A = {"v"'):src.index('def ranked')],ns)
if arm=='head': ns['instrument']()
A=ns['A']; os.makedirs(out,exist_ok=True)
def save(k,v,t): json.dump({'key':k,'approach':A['v'] if arm=='head' else None,'seconds':time.time()-t,'v':v},open(f"{out}/{arm}-{'-'.join(map(str,k))}.json",'w'))
if what=='parity':
    from tests import discrete_law_longitudinal_horizon as law_
    from tests.studies import canonical_long_horizon_ltmle_parity as a, canonical_long_horizon_lmtp_parity as b, long_horizon_parity as P
    from tests.studies.evidence.seeds import replicate_seed
    J=[(m,s.name,r) for r in range(20,300) for m in(a,b) for s in m.SCENARIOS]
    for m,name,r in J[part::parts]:
        T={s.name:s for s in m.SCENARIOS}; s=T[name]; n=m.STUDY.sizes(m.PRIMARY_N)[name]; t=time.time(); A['v']=math.inf
        f=law_.draw(s.K,s.m,n,replicate_seed(m.STUDY,name,r),s.law)
        rows=P._fit_one(m.STUDY,T,m.ESTIMATORS,(name,r,n),f)
        save((name,r),{str(q['estimand']):[float(q['estimate']),float(q['std_error']),bool(q['covered'])] for q in rows},t)
else:
    from tests.studies import ep_hte3 as E
    J=[(c,r) for r in range(1,21) for c in E.CELLS if c.label=='C6']
    for c,r in J[part::parts]:
        t=time.time(); A['v']=math.inf; x=E.python_phase(c,E.draw(c,r),r)
        save((c.label,r),{'theta':x.theta.tolist(),'ise':[x.ise_cleverly,x.ise_oracle,x.ise_t]},t)
print('done')
