from retry import *
from visible import frame,CTMLE,ParametricOutcome
from cleverly.estimators.serialize import dumps,loads
import warnings,pickle
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from cleverly.learners import SuperLearner
from cleverly.estimators import TMLE
import pandas as pd
warnings.simplefilter('ignore')
def parents():
    for seed in range(6):
        g=np.random.default_rng(seed)
        x=g.normal(size=400)
        q=expit(-4+.1*x)
        a=g.binomial(1,expit(x))
        df=pd.DataFrame(dict(Q=q,A=a,Y=g.binomial(1,expit(x+a))))
        try:
            sl=SuperLearner([('null',DummyClassifier()),('poly',M())],task='classification',
                meta_learner='discrete',n_folds=3,random_state=0).fit(q[:,None],a)
            print('SL',seed,sl.diagnostics_.failed,sl.predict(q[:1,None]).item())
        except Exception as e: print('SL',seed,type(e).__name__)
        try:
            r=TMLE(estimands=('ate',),cross_fit=False,simultaneous=False,n_bootstrap=10,n_jobs=1,
                random_state=0,outcome_learner=LogisticRegression(),treatment_learner=M()).fit(
                df,outcome='Y',treatment='A',covariates=['Q']).single()
            print('boot',seed,r['ate'].psi,r.bootstrap.n_failed,r['ate'].bootstrap.ci)
        except Exception as e: print('boot',seed,type(e).__name__,str(e)[:40])
parents()
install()
parents()
for kind in ('weights','cluster','unit','one','ordinary'):
    df=frame(-9,.1,0)
    kwargs={}
    h=1
    if kind=='weights': kwargs['weights']='wt'; df['wt']=np.linspace(.4,1.6,400)
    if kind=='cluster': kwargs['id']='cl'; df['cl']=np.repeat(np.arange(100),4)
    if kind=='unit': h=1000
    if kind=='one': df.Y=.2
    df.Y*=h
    try:
        r=CTMLE(strategy='oat',q_bounds=(0.,float(h)),outcome_learner=ParametricOutcome(),
            treatment_learner=M(),cross_fit=True,n_folds=5,repeats=3,simultaneous=False,
            estimands=('ey0','ey1','ate'),random_state=0).fit(df,outcome='Y',treatment='A',covariates=['X'],**kwargs).single()
        copy=loads(dumps(r))
        print(kind,r['ate'].psi/h,r['ate'].inference,r['ate'].ci,copy['ate'].ci)
        print('gap',st.fitted_stack(copy,draw=0).targeted_mismatch)
    except Exception as e: print(kind,type(e).__name__,str(e)[:150])
g=np.random.default_rng(0)
x=g.normal(size=400)
a=g.binomial(1,expit(x))
q=expit(-9+.1*x)
for d in [1,2,3,4,5,8]:
    for s in [.1,.001]:
        try:
            f=M(degree=d).fit(expit(-9+s*x),a)
            print(d,s,'ok',f.score_norm_)
        except Exception as e: print(d,s,str(e)[:36])
f=M().fit(q,a)
for h in (1,1e-80,1e80):
    t=M().fit(np.r_[q,.99],np.r_[a,1],np.r_[np.full(400,h),0])
    print(h,max(abs(t.predict(q)-f.predict(q))))
t=pickle.loads(pickle.dumps(f))
print('pickle',max(abs(t.predict(q)-f.predict(q))))
t.fit(expit(x),a)
print('refit',hasattr(t.diagnostics_,'retry'))
for label,v,y,w in [('all1',x,np.ones(400),None),('cut',x,x>0,None),('tie',[-2,-1,0,0,1,2],[0,0,1,0,1,1],None),
    ('zero',[-2,-1,0,1,2],[0,1,0,1,0],[1,1,1,1,0]),('alternate',[-2,-1,0,1,2],[0,1,0,1,0],None),
    ('clip',[-40,-30,30,40],[0,1,0,1],None),('tiny',x,np.where(x>0,1-1e-14,1e-14),None)]:
    try: print(label,M().fit(expit(v),y,w).diagnostics_)
    except Exception as e: print(label,str(e)[:60])

