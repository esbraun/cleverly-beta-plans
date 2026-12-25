# dose law: K high doses, others 0..spread, risk p0 at dose 0 and p0+b*dose; optional modifier A1
import sys,multiprocessing as mp; from rv import *
K,sp,p0,ph,mod,reps=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5],int(sys.argv[6])
def one(r):
    rng=np.random.default_rng([317,K,r]); n=2000; W=rng.normal(size=n); A1=rng.integers(0,2,n); L2=rng.normal(size=n)
    A2=rng.permutation(np.r_[rng.uniform(.9,1.1,K),np.maximum(rng.uniform(-sp,sp,n-K),0)]); y=(rng.random(n)<p0+(ph-p0)*A2)*1.
    f=pd.DataFrame(dict(W=W,A1=A1,L2=L2,A2=A2,Y=y)); hi=A2>.5
    try: res=StructuralNestedMean(None,blip_features={1:[],2:['A1'] if mod=='A1' else []},n_folds=5,random_state=1,simultaneous=False,outcome_learner=GLM(family='binomial'),treatment_learner=GLM(family='binomial'),regression_learner=GLM(family='gaussian')).fit(f,outcome='Y',treatment=['A1','A2'],baseline=['W'],time_varying=[[],['L2']],family='binomial',continuous_treatment=['A2'])
    except Exception as e: return str(e)[:200]
    o,F=analyze(res); o['const']=y[hi].sum()==0 or y[hi].mean()==1; return o
if __name__=='__main__':
    with mp.Pool(2) as p: O=p.map(one,range(reps),chunksize=5)
    bad=[o for o in O if isinstance(o,str)]; O=[o for o in O if not isinstance(o,str)]; print(sys.argv[1:],'refused',len(bad),bad[:1])
    for t,tr in (('blip[A2:dose:intercept]',ph-p0),('blip[A2:dose:A1]',0.)):
        if t not in O[0]: continue
        report('all',O,t,tr)
        for nm,S in (('const',[o for o in O if o['const']]),('varies',[o for o in O if not o['const']])):
            if S: report('  '+nm,S,t,tr); ev=[o[t]['share2'] for o in S]; h=np.array([o[t]['share2']<.5 or o[t]['share']>.1 for o in S]); c0=np.array([o[t]['new'][0]<=tr<=o[t]['new'][1] for o in S]); print('     events min/max',np.min(ev).round(3),np.max(ev).round(3),'shown',(~h).sum(),'covered',c0[~h].sum())
