import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'build-review-2'))
import check
from more import *
from dataclasses import replace
from cleverly.inference._readings import remeasure
from sklearn.linear_model import LinearRegression
def marks(e):
    return sorted((c.code,c.where,round(c.count,5)) for c in e.cautions if c.code in ('poor_overlap','limits_bind') and c.where!='stored omission reach')
def probe(label,e,cl=None):
    small=remeasure(e,replace(e,variance=e.variance*1e-6),cl)
    large=remeasure(e,replace(e,variance=e.variance*1e6),cl)
    print(label,e.name,'shift',any(k=='poor_overlap' for k,w,v in marks(small)), 'large',marks(large),'numerators',len(getattr(e,'_readings',())))
def fit(data=d,names=('ey1','ey0','ate'),options=opt,**extra):
    return TMLE(cross_fit=False,estimands=names,**options).fit(data,**kw,**extra).single()
w=fit(d.assign(w=np.where(d.X,3.,1.)),weights='w')
print('weights',marks(w['ate']),sorted(marks(w['ey0'])+marks(w['ey1'])))
probe('one',fit(names=('ey1',))['ey1'])
r=np.random.default_rng(2)
probe('continuous',fit(d.assign(Y=d.Y*3+r.normal(size=len(d))),options={**opt,'outcome_learner':LinearRegression()})['ey1'])
cl=np.arange(len(d))//10
e=fit(d.assign(cl=cl),id='cl')['ey1']
probe('clusters',e,cl);probe('without labels',e)
for e in fit(d.assign(A=np.arange(len(d))%3),names=('ey',)).estimates.values(): probe('multi',e)
for k in (1,2):
    f=LTMLE({'always':1,'never':0},reference='never',n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d.assign(A=r.binomial(1,.5,len(d)),B=r.binomial(1,.5,len(d))),outcome='Y',baseline=['X'],treatment=['A','B'][:k],time_varying=[[]]*k)
    probe(str(k)+' visits',f.estimates['ey_regimen[always]'])
