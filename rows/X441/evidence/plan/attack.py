"""Independent public refits using the two risk-only proposals, on fresh data."""
from probes.reproduce import draw,m
from tests.unit.test_policy_ratio_interval import _mar_fit
from cleverly.estimators.serialize import dumps, loads
from scipy.optimize import brentq
from scipy.special import ndtr
import numpy as np
import warnings,inspect
warnings.simplefilter('ignore')
h=m.H
original=h._mar_bound
def radius(d,s,z):
    if s==0:return d
    f=lambda x: ndtr((d-x)/s)+ndtr((-d-x)/s)-2*ndtr(-z)
    return brentq(f,0,d+(z+1)*s,xtol=1e-16)
h.radius=radius
txt=inspect.getsource(original).replace('best = 0.0','best = extra = 0.0').replace('best = max(best, float(np.max(reach, initial=0.0)))','''if kind=="level":
                    for distance,sd,rc in zip(d[empty],moved[empty],reach[empty]):
                        if mode=="D":
                            extra=max(extra,(radius(distance,sd,z)/z)**2-baseline**2)
                        elif distance>=baseline:
                            extra=max(extra,rc/z**2)
                best = max(best, float(np.max(reach, initial=0.0)))''').replace('max(0.0, best / z**2 - credit)','max(extra, best / z**2 - credit)')
es,truth,n,notes,w,d=draw(14,0)
print('BASE',es[4].ci)
d['weight']=np.where(np.arange(len(d))%23,1.,0.)
for mode in ['BASE','D','E']:
    h.mode=mode
    exec('from __future__ import annotations\n'+txt,vars(h))
    if mode=='BASE':h._mar_bound=original
    print(mode,draw(14,0)[0][4].ci)
    for key in ['weights','cluster','repeats','constant','unit','swap']:
        a=d.copy()
        kw={}
        if key=='weights':kw['weights']='weight'
        if key=='cluster':
            a['Z']=np.arange(len(a))//4
            kw['id']='Z'
        if key=='repeats':kw['repeats']=3
        if key=='constant':a.loc[a.R==1,'Y']=0
        if key=='unit':a['Y']=a.Y*100
        if key=='swap':a['A']=1-a.A
        try:
            f=_mar_fit(a,**kw)
            name='ey0' if key=='swap' else 'ey1'
            e=f[name]
            print(key,e.psi,e.ci,e._added,e.inference)
            if key=='weights':
                b=_mar_fit(a.iloc[::-1].assign(weight=a.weight*37).reset_index(drop=True),**kw)
                ret,_=f.estimator.retarget(f.data,f.nuisance,estimands=f.config.estimands)
                print('retarget',ret[name].psi,ret[name]._added,ret[name].variance,e.variance)
                from cleverly.inference.results import transform_estimate,Transform
                print('log scale variance ratio times psi squared',transform_estimate(e,Transform.log())._added*e.psi**2/e._added if e._added else None)
                for label,x in [('saved',loads(dumps(f))[name]),('refit',ret[name]),('reverse',b[name])]:
                    print(label,x.ci,np.max(abs(np.subtract(x.ci,e.ci))))
                print('RR native and later',f['rr'].ci,f.ratio('ey1','ey0',kind='rr').ci)
        except Exception as exc:print(key,type(exc).__name__,str(exc)[:120])
print('sum then square',h._cluster_credit(np.array([.03,-.02]),np.array([0,0])),h._cluster_credit(np.array([.03,-.02]),np.arange(2)))
for d0,s0 in [(.3,.2),(.3,0),(1e-8,.1),(.01,.007)]:
    print('d, sd, z=2, radius',d0,s0,radius(d0,s0,2))
