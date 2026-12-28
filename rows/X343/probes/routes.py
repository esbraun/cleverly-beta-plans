"""Two routes of the point fit: a dose-response model of a continuous dose, and the calibration slope of an external score.
usage: routes.py <draws> <law,...>
  dose_<rows>_<risk in the group>_<elsewhere>   600 rows, uniform dose, model 1, a, v over the doses .1 to .9, the coefficient of v
  score_<high scores>_<rows>_<risk, untreated>_<treated>_<elsewhere>[_<top of the low scores, .02>][_cv]  the slope of the effect on the score"""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np,pandas as pd,warnings; from joblib import Parallel,delayed
C={}
def patch():
    import cleverly.inference.influence as I, cleverly.effect_curves as ec
    if hasattr(I,'_o'): return
    I._o=I.correct
    def cc(p,J,*q,**w): C['c']=(p,J,I._o(p,J,*q,**w)); return C['c'][2]
    I.correct=cc; ec.correct=cc
def loading(j,n):
    p,J,cor=C['c']; b=p[0]; g=b.loading.T@np.linalg.inv(J).T[:,j]
    return (np.asarray(b.design)@g).reshape(n,-1),np.asarray(b.score).reshape(n,-1),np.asarray(b.residual),np.sum(cor.curve[:,j]**2)
def dose(law,seed):
    import sim; from cleverly.estimators import TMLE; from cleverly.msm import MSM; from sklearn.linear_model import LogisticRegression
    _,k,p1,p0=law.split('_'); k=int(k); p1,p0=float(p1),float(p0)
    r=np.random.default_rng(seed); n=600; v=np.zeros(n); v[:k]=1; x=r.normal(size=n); a=r.uniform(0,1,n); y=r.binomial(1,p0+(p1-p0)*v)*1.; tv=p1-p0
    res=TMLE(msm=MSM.linear(doses=(.1,.9),modifiers=('V',),interaction=False),outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),cross_fit=False,random_state=0,simultaneous=False).fit(pd.DataFrame(dict(V=v,X=x,A=a,Y=y)),outcome='Y',treatment='A',treatment_kind='continuous',covariates=['V','X']).single()
    j=[i for i,z in enumerate(res.estimates) if '[V]' in z][0]; e=list(res.estimates.values())[j]; names=list(res.estimates)
    d,s,q,V=loading(j,n); eta=(d*s).sum(1); on=(a>=.1)&(a<=.9); g=np.linalg.inv(C['c'][1]).T[:,j]
    D=np.column_stack([np.ones(n),a,v])[:,:len(g)]; l=D@g*on; part=np.zeros(n); part[on]=sim.part(D[on],y[on],g)
    ratio=np.divide(eta,l,out=np.zeros(n),where=np.abs(l)>1e-12)
    assert np.all(ratio>=-1e-9) and np.allclose(eta[~on],0),(names,ratio.min())
    s_=sim.share2([(l[on],eta[on],(part*ratio)[on],y[on],np.mean(q.reshape(n,-1)[on]**2))],V)[-1]
    lo,up=(e.ci_lower,e.ci_upper) if hasattr(e,'ci_lower') else e.ci
    return dict(law=law,case='silent' if np.ptp(y[:k][on[:k]])==0 else 'varies',label=e.support.label,s=s_,shown=e.supplies_inference,cov=float(lo<=tv<=up) if e.supplies_inference else np.nan)
def score(law,seed):
    import sim; from cleverly import CausalStudy,ConditionalContrast,PointTreatment; from cleverly.bases import Linear,Modifiers; from sklearn.linear_model import LogisticRegression
    z=law.split('_'); k,n=int(z[1]),int(z[2]); q0,q1,qe=map(float,z[3:6]); low=float(z[6]) if len(z)>6 and z[6]!='cv' else .02; kw=dict(n_folds=5) if z[-1]=='cv' else dict(cross_fit=False)
    r=np.random.default_rng(seed); a=r.permutation(np.arange(n)%2); v=r.uniform(0,low,n); v[:k]=r.uniform(.9,1,k); hi=v>.5
    y=r.binomial(1,np.where(hi,q0+(q1-q0)*a,qe))*1.; Z=np.c_[np.ones(n),v]; tv=np.linalg.lstsq(Z,(q1-q0)*hi,rcond=None)[0][1]
    e=CausalStudy(pd.DataFrame(dict(W=v,S=v,A=a,Y=y)),design=PointTreatment(outcome='Y',treatment='A',adjustment=('W',))).identify(ConditionalContrast(Modifiers(['W']),scale='difference',model=Linear(['W'])))
    s=e.assess_score('S',computed_from=['W'],score_kind='external',scale='difference',outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),random_state=0,**kw); c=s.estimates['calibration[S]']
    d,sc,q,V=loading(2,n); eta=(d*sc).sum(1); B=np.c_[np.ones(n),v-v.mean()]
    l=n*(B@np.linalg.inv(B.T@B)[:,1])*(2*a-1); H=eta/l; assert (H>0).all()              # H: the fitted weights
    D=np.c_[Z*(a==1)[:,None],Z*(a==0)[:,None]]; g=np.linalg.lstsq(D,l,rcond=None)[0]
    s_=sim.share2([(l,eta,H*sim.part(D,y,g),y,np.mean(q**2))],V)[-1]
    lo,up=(c.ci_lower,c.ci_upper) if hasattr(c,'ci_lower') else c.ci; h=[np.ptp(y[:k][a[:k]==w])==0 for w in(0,1)]
    return dict(law=law,case='both arms silent' if all(h) else 'one arm silent' if any(h) else 'varies',label=c.support.label,s=s_,shown=c.supplies_inference,cov=float(lo<=tv<=up) if c.supplies_inference else np.nan)
def one(law,seed):
    warnings.simplefilter('ignore'); patch()
    try: return (dose if law[0]=='d' else score)(law,seed)
    except Exception as x: return dict(law=law,err=repr(x)[:200])
if __name__=='__main__':
    import routes as X
    t=pd.DataFrame(Parallel(4)(delayed(X.one)(l,s) for l in sys.argv[2].split(',') for s in range(int(sys.argv[1]))))
    if 'err' in t: print(t.err.value_counts().head().to_string()); t=t[t.err.isna()]
    t=t[t.shown.astype(bool)]; q=lambda d:f"{len(d)}: {d['cov'].mean():.3f}" if len(d) else '0'
    for l,d in t.groupby('law',sort=False):
        w=d.s>.1; print(l,'| today',q(d),'| withheld',q(d[w]),'| kept',q(d[~w])); print(d.assign(rule=np.where(w,'withholds','shows')).groupby(['case','label','rule'])['cov'].agg(['size','mean']).round(3).to_string())
