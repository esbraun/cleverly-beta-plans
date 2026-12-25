import sys,multiprocessing as mp; from rv import *
from sklearn.linear_model import LogisticRegression as LR
B='blip[A2:1:intercept]'
def equi(r):
    rng=np.random.default_rng([91,r]); n=2000; W=rng.normal(size=n); A1=rng.integers(0,2,n)
    s=rng.permutation(np.r_[np.zeros(970),np.ones(60),2*np.ones(970)]); A2=np.where(s==1,rng.integers(0,2,n),(s==2)*1).astype(int)
    y=(rng.random(n)<np.where(s==1,.01,.3)+.03*A2)*1.
    f=pd.DataFrame(dict(W=W,A1=A1,M=(s==1)*1.,H=(s==2)*1.,A2=A2,Y=y))
    try: res=StructuralNestedMean(None,blip_features={1:[],2:[]},n_folds=5,random_state=1,simultaneous=False,outcome_learner=LR(C=100),treatment_learner=LR(C=100),regression_learner=GLM(family='gaussian')).fit(f,outcome='Y',treatment=['A1','A2'],baseline=['W'],time_varying=[[],['M','H']],family='binomial')
    except Exception as e: return str(e)[:200]
    o,F=analyze(res); m=s==1; o['const']=len(np.unique(y[m]))==1; return o
D='blip[A2:1:intercept]'
def dose(r,spread=.1):
    rng=np.random.default_rng([93,r]); n=2000; W=rng.normal(size=n); A1=rng.integers(0,2,n); L2=rng.normal(size=n)
    A2=rng.permutation(np.r_[rng.uniform(.9,1.1,12),np.maximum(rng.uniform(-spread,spread,n-12),0)]); y=(rng.random(n)<.05+.05*A2)*1.
    f=pd.DataFrame(dict(W=W,A1=A1,L2=L2,A2=A2,Y=y)); hi=A2>.5
    try: res=StructuralNestedMean(None,blip_features={1:[],2:[]},n_folds=5,random_state=1,simultaneous=False,outcome_learner=GLM(family='binomial'),treatment_learner=GLM(family='binomial'),regression_learner=GLM(family='gaussian')).fit(f,outcome='Y',treatment=['A1','A2'],baseline=['W'],time_varying=[[],['L2']],family='binomial',continuous_treatment=['A2'])
    except Exception as e: return str(e)[:300]
    o,F=analyze(res); o['const']=len(np.unique(y[hi]))==1; return o
def dose02(r): return dose(r,.02)
def sat(r,risk=.02,k=2):
    rng=np.random.default_rng([92,r]); n=2000; W=rng.normal(size=n); M=rng.integers(0,2,(n,3)); A1=rng.integers(0,2,n); A2=rng.integers(0,2,n)
    y=(rng.random(n)<risk*(1+.5*A2))*1.
    f=pd.DataFrame(dict(W=W,M1=M[:,0],M2=M[:,1],M3=M[:,2],A1=A1,L2=rng.normal(size=n),A2=A2,Y=y))
    ft=['M1','M2',('M1','M2')] if k==2 else ['M1','M2','M3',('M1','M2'),('M1','M3'),('M2','M3'),('M1','M2','M3')]
    try: res=fit(f,{1:[],2:ft},'bin',regs={'01':[0,1],'00':[0,0]},ref='00',base=('W','M1','M2','M3'))
    except Exception as e: return str(e)[:200]
    return analyze(res)[0]
def sat2(r): return sat(r,.01,2)
def sat3(r): return sat(r,.02,3)
J=dict(dose=(dose,None,.05),dose02=(dose02,None,.05),equi=(equi,B,.03),sat2=(sat2,'ate_regimen[01 vs 00]',.005),sat3=(sat3,'ate_regimen[01 vs 00]',.01))
if __name__=='__main__':
    fn,t,tr=J[sys.argv[1]]
    with mp.Pool(2) as p: O=p.map(fn,range(int(sys.argv[2])),chunksize=5)
    bad=[o for o in O if isinstance(o,str)]; O=[o for o in O if not isinstance(o,str)]; print('refused',len(bad),bad[:1])
    if O and t is None: t=[k for k in O[0] if k.startswith('blip[A2')][0]
    if O: report(sys.argv[1],O,t,tr)
    if O and 'const' in O[0]: report('  middle constant',[o for o in O if o['const']],t,tr); report('  middle varies',[o for o in O if not o['const']],t,tr)
