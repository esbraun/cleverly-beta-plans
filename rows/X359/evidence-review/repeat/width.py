import sys,warnings
warnings.simplefilter('ignore')
sys.path.append('plans/rows/X359/evidence')
from form import *
import measure as m
from cleverly.targets import base
from unittest.mock import patch
from dataclasses import replace
orig=base.effect_modification_coefficients
def corrected(y,t,h,model,w,scaler,obs,corrections,**kwargs):
    q=np.column_stack([t.arms[k] for k in (0,1)])
    x=model.design
    _,beta,_,_,C,_=fit(x,a,y,g,q,w,degree=3,solve=False)
    project=model.project
    def change(self,predictions,weights):
        f=project(predictions,weights)
        b=f.beta-np.linalg.solve(f.jacobian,(w[:,None]*C).mean(0))
        assert np.allclose(b,beta)
        return replace(f,beta=b)
    with patch.object(type(model),'project',change):
        return orig(y,t,h,model,w,scaler,obs,{1:C,0:0*C},**kwargs)
R=[]
for i in range(12):
    f,_=m.draw('two','binary',1000,np.random.default_rng(359+i))
    a=f.A.to_numpy(int);g=f[['p0','p1']].to_numpy()
    old=m.fit(f,'binary','two',**m.reduced('cubic'))
    with patch.object(base,'effect_modification_coefficients',corrected):
        new=m.fit(f,'binary','two',guard=())
    E=list(old.estimates.values());F=list(new.estimates.values())
    if i==0:print([(e.support.label,e.inference) for e in E+F],flush=True)
    if not all(e.support.label=='supported' and e.inference=='influence_curve' for e in E):continue
    width=lambda e:e.ci[1]-e.ci[0]
    ratios=[width(u)/width(v) for u,v in zip(F,E)]
    R.append(ratios)
    if max(ratios)>1.05:print(359+i,ratios,[width(e) for e in E],[width(e) for e in F],flush=True)
print(len(R),np.mean(np.array(R)>1,0),np.median(R,0),np.max(R,0))
