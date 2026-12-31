"""M1: the placebo null of a working-model coefficient in new units (plan's own prototype)."""
import warnings; warnings.simplefilter('ignore')
import sys
from trial import *
from cleverly.validation import refute as R
import cleverly.longitudinal.msm as lm
enable()
from cleverly.validation.refute import _msm_reference
def scaled_reference(x,name):
    m=x.nuisance.msm; X=np.asarray(m.design); h=np.asarray(m.weights); w=np.asarray(x.data.weights)
    g=np.einsum('i,ij,ijp,ijq->pq',w,h,X,X); d=np.sqrt(np.diag(g)); X=X/d
    q=np.linalg.qr((X*np.sqrt(w[:,None]*h)[...,None]).reshape(-1,len(d)),mode='r')
    rows=np.einsum('i,ij,ijp->pi',w,h,X)
    op=np.linalg.solve(q,np.linalg.solve(q.T,rows)); j=[f'msm[{t}]' for t in m.terms].index(name)
    return np.max(abs(op[j]))/np.max(abs(op))
def go(m,s,seed,n=600):
    r=np.random.default_rng(seed); z,w=r.normal(size=(2,n)); a=r.binomial(1,.5,n); y=.5*z+.3*w+.2*a+r.normal(size=n)
    d=pd.DataFrame(dict(Y=y,A=a,V=m+s*z,W=w))
    from sklearn.linear_model import LinearRegression
    return TMLE(random_state=3,simultaneous=False,cross_fit=False,msm=MSM.linear(modifiers=('V',)),
      outcome_learner=make_pipeline(StandardScaler(),LinearRegression()),treatment_learner=make_pipeline(StandardScaler(),LogisticRegression())).fit(d,outcome='Y',treatment='A',covariates=['V','W']).single()
for m,s in [(0,1),(0,1e4),cases['K'],cases['birth'],cases['year'],(5000,1),(0,1e8),(0,1e10),(0,1e12),(0,1e-12)]:
    x=go(m,s,1); out=[]
    for t in x.nuisance.msm.terms:
        nm=f'msm[{t}]'; ref=_msm_reference(x,nm)
        out.append(f"{t}: exact={ref.exact} null*s={ref.value*(s if 'V' in t else 1):.4f} scaled={scaled_reference(x,nm):.0e}")
    print(m,s,'|',' | '.join(out),flush=True)
c=0
for seed in range(388,408):
    x=go(0,1e12,seed); c+=_msm_reference(x,'msm[V]').exact
print('false exact zero at 1e12:',c,'of 20')
