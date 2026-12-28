"""Findings 1 and 2: contrasts of hazard fits. usage: combos.py <probes dir>"""
import sys; sys.path.insert(0,sys.argv[1])
import oth,surv,inspect,numpy as np,cleverly.longitudinal.msm as M,warnings
from cleverly import ReplicateDesign
from cleverly.inference._projection_leverage import combine
warnings.simplefilter('ignore')
s=inspect.getsource(surv.comp).split('    es=')[0]
surv.ReplicateDesign=ReplicateDesign
def make(rep):
    z=s
    if rep:
        z=z.replace("    d=LongitudinalData","""    ps=np.arange(n)%20; cols=tuple('rw%d'%i for i in range(20))
    for i,c in enumerate(cols): f[c]=np.where(ps==i,0.,20/19)
    f['wt']=1.
    d=LongitudinalData""").replace("baseline=['V','X']","baseline=['V','X'],weights='wt',replicates=ReplicateDesign(cols,'JK1')").replace("tol=1e-2","tol=1e-2,competing_learner=LogisticRegression(),replicate_variance='%s'"%rep)
    ns=dict(vars(surv)); exec(z+'    return res',ns); return ns['comp']
for rep in (None,'linearized','refit'):
    try: r=make(rep)('cr-2_40_1000_.35_1_1-identity',7)
    except Exception as e: print(rep,repr(e)[:200]); continue
    k=[q for q in r.estimates if '[v' in q]; x,y=[r.estimates[q] for q in k]
    c=combine([(1,x.deciding[0]),(-1,y.deciding[0])]); q=r.contrast(lambda u:u[0]-u[1],k)
    print(rep,x.inference,'same design',x.deciding[0].design is y.deciding[0].design,'combine',c is not None,'contrast',q.psi,q.inference,len(q.deciding),q.plugin_std_error)
