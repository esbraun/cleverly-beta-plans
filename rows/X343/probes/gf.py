import sys,warnings; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); warnings.simplefilter('ignore')
import numpy as np,pandas as pd
from joblib import Parallel,delayed
from cleverly.longitudinal import ParametricGFormula, LongitudinalData
def one(law,s):
    warnings.simplefilter('ignore')
    r=np.random.default_rng(s); n=600; pa={'few':.1,'mid':.2}[law.split('_')[0]]; x=r.normal(size=n)
    a=r.binomial(1,pa**.5,n); a2=r.binomial(1,pa**.5,n); risk=float(law.split('_')[1])
    pr=np.where(a*a2==1,risk,np.where(a+a2==1,(risk+.5)/2,.5)); cost=law.endswith('cost')
    if law.endswith('lgt'):
        ex=lambda z:1/(1+np.exp(-z)); lo=np.log(risk/(1-risk)); pr=ex((lo/2)*(a+a2))
    y=r.binomial(1,pr)*(r.uniform(0,2,n) if cost else 1.)
    d=LongitudinalData.from_frame(pd.DataFrame(dict(X=x,A=a,A2=a2,Y=y)),outcome='Y',treatment=['A','A2'],baseline=['X'],time_varying=[[],[]])
    try: e=ParametricGFormula({'never':0,'always':1},n_draws=1,random_state=0,simultaneous=False).fit(d).estimates['ey_regimen[always]']
    except Exception as x_: return dict(law=law,err=repr(x_)[:150])
    m=(a*a2==1); ci=getattr(e,'confidence_interval',None)
    se=np.sqrt(np.sum(np.asarray(e.influence_curve)**2))/n if e.influence_curve is not None else np.nan
    # model-implied truth for a linear mean: additive law, so the truth is risk
    return dict(law=law,const=np.ptp(y[m])==0,m=m.sum(),shown=e.supplies_inference,cov=abs(e.psi-risk)<=1.96*se,est=e.psi,se=se,risk=risk)
laws=sys.argv[2].split(',')
t=pd.DataFrame(Parallel(4)(delayed(one)(l,s) for l in laws for s in range(int(sys.argv[1]))))
if 'err' in t: print(t.err.value_counts()); t=t[t.err.isna()]
print(t.groupby(['law','const']).agg(n=('cov','size'),shown=('shown','sum'),cov=('cov','mean'),m=('m','mean'),est=('est','mean'),sd=('est','std'),se=('se','mean')))
