import screen as s
import numpy as np
from scipy.special import logit
from unittest.mock import patch

d,t=s.sample('few',5)
def run(d):
    return s.c.TMLE(outcome_learner=s.c.ix(),treatment_learner=s.c.lr(),
        missingness_learner=s.c.ix(),cross_fit=False,random_state=5,
        simultaneous=False,estimands=('ey0','ey_obs','paf','rr','or')).fit(
        d,delta='R',outcome='Y',treatment='A',covariates=['W']).single()

with s.warnings.catch_warnings():
    s.warnings.simplefilter('ignore')
    f=run(d)
    for kind in ('rr','or'):
        e=f.ratio('ey0','ey_obs',kind=kind)
        print(kind,f[kind]._added,e.psi,e._added,e.ci)
    for v in (0,1):
        try:
            print(v,run(d.assign(Y=d.Y*0+v))['paf'].inference)
        except ValueError as err:
            print(v,str(err)[:96])
    for fn in (s.original,s.bind):
        s.pairs=[]
        with patch.object(s.res,'attributable',fn):
            f=s.fit('few',5,'strata')[0]
            print([(k,e.std_error) for k,e in f.estimates.items() if k.startswith('paf')])
x=.15
print(.1/x,np.log(x/.05),.1/(x*(1-x)),logit(x)-logit(.05))
B=np.array([.05,.12])
O=np.array([.15,.2])
print(np.mean(B*.1/O**2),np.mean(B/(O-.1)-B/O),B.mean()/(O.mean()-.1)-B.mean()/O.mean())
for y in ([1.],[np.nan],[0.],[.5]):
    a=np.ones(1)
    print(y,s.fix.ratio_reach(a,np.array(y),.05,None,0*a,.1*a,a,0,.05,.0975))
