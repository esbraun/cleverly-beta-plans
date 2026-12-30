from fits import *
from paf_missing_cv import fit
from collections import Counter
def trial(i):
    n=3000;r=np.random.default_rng([35210,i])
    W=r.binomial(1,.5,n);A=r.binomial(1,.04,n)
    R=r.binomial(1,.9-.2*A-.2*W);Y=np.where(R,r.binomial(1,.035+.03*W),np.nan)
    f=TMLE(outcome_learner=IX(),treatment_learner=LR(),missingness_learner=IX(),cross_fit=False,simultaneous=False,random_state=0,estimands=("ey0","ey_obs","paf","par")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W,R=R)),delta="R",outcome="Y",treatment="A",covariates=["W"]).single()
    E=f.estimates;arm=next(v for m,v in E.items() if m.startswith(('ey0','ey[')))
    rec=arm._record;nd=rec.population.nodes[0];S=TiltInputs(f,f.repeats[0])
    p=S.mechanism;g=LR().fit(W[:,None],A).predict_proba(W[:,None]);ix=(np.arange(n),A);known=R==1
    e1=rec.residuals[0];e0=Y-S.regression('natural_course')[ix]
    if i==0:print(missingness_tilt(f,[-1,1,2],estimands=[m for m in E if m.startswith(('par','paf'))]).to_frame()[['estimand','gamma','interval_status']],flush=True)
    for nm,d,c in [('par',-1,1),('paf',-1/E['ey_obs'].psi,arm.psi/E['ey_obs'].psi**2)]:
        e=next(v for m,v in E.items() if m.startswith(nm))
        part=lambda x:observed_mean(A,known,Y,0,g,nd.bounded,nd.raw,p,e1,x,rec.predictions[0],d,c)
        old=hidden(rec,replace(rec,chances=(nd.raw,),residuals=(np.where(known,Y-rec.predictions[0][ix],0.),)),d,c,natural=True)
        lim=lambda t:replace(e,scale='difference',bounds=None,skew_interval=True,variance=e._default_variance()+t,components=None,_record=None)._interval_limits(.05,0.)
        limits=[e.plugin_interval,lim(old),lim(part(e1)),lim(part(e0))]
        yield [nm,*[int(h<0) for l,h in limits],*[int(l<=0<=h) for l,h in limits],int(abs(part(e1)-part(e0))>1e-18)]
if __name__=='__main__':
    print('CV',fit((0,5)))
    df=pd.DataFrame([x for i in range(int(sys.argv[1])) for x in trial(i)])
    print('counts: high misses, coverage (today,old,single,two), unequal T')
    print(df.groupby(0).sum())
    for a,b in [(.0325,.001),(.0325,.002),(.0645,0)]:
        print('conservative pilot projected lower',round(a-b-2.576*np.sqrt((a+b-(a-b)**2)/4000),5))
