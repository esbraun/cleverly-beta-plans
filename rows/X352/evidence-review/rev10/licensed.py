from fits import *
from cleverly.inference._hidden import _cuts,_reach
def trial(i):
    n=3000;rng=np.random.default_rng([35212,i]);g=.35
    w=np.linspace(-1,1,5)
    Q=expit(np.stack([-3+.35*w,-1.4+1*w]))
    P=expit(np.stack([1.4+.45*w,.3-4.6*w]))
    W=rng.integers(5,size=n);A=rng.binomial(1,g,n);R=rng.binomial(1,P[A,W])
    Y=np.where(R,rng.binomial(1,Q[A,W]),np.nan)
    f=TMLE(outcome_learner=IX(),treatment_learner=LR(),missingness_learner=IX(),cross_fit=False,simultaneous=False,random_state=0,estimands=("ey0","ey_obs","paf","par")).fit(pd.DataFrame(dict(Y=Y,A=A,W=w[W],R=R)),delta="R",outcome="Y",treatment="A",covariates=["W"]).single()
    names=[m for m in f.estimates if m.startswith(('par','paf'))]
    rec=next(v for m,v in f.estimates.items() if m.startswith(('ey0','ey[')))._record
    I=TiltInputs(f,f.repeats[0]);b=I.propensity(next(x for x in f.repeats[0].fluctuations if x!='natural_course'))
    a=LR().fit(w[W,None],A).predict_proba(w[W,None]);ix=(np.arange(n),A)
    EST.clear();frame=missingness_tilt(f,[-1,2],estimands=names).to_frame()
    for gam in [-1,2]:
        es,cap=EST[gam];s,o=cap['a'],cap['n']
        t=np.exp(gam);h=lambda u:t*u/(1+(t-1)*u)
        m=lambda u,p:p*u+(1-p)*h(u)
        K=lambda u,p:p+(1-p)*t/(1+(t-1)*u)**2
        u,p=s.outcome,s.mechanism;v,j=o.outcome[ix],o.mechanism[ix]
        base=m(u,p)[:,0].mean();obs=m(v,j).mean()
        L=m(Q,P);arm=L[0].mean();nat=(L[0]*(1-g)+L[1]*g).mean()
        e1=Y-u[ix];e0=Y-v;k=K(u,p);ko=K(v,j)
        for name in names:
            e=es[name];paf=name.startswith('paf')
            d,c=(-1/obs,base/obs**2) if paf else (-1,1)
            true=1-arm/nat if paf else nat-arm
            T=observed_mean(A,R.astype(bool),Y,0,a,b*p,a*p,p,e1,e0,rec.predictions[0],d,c,k)
            parts=np.zeros(3)
            for l in range(2):
                follow=A==l;on=d*(l==0);mass=k[:,l]*abs(on+c*a[:,l])
                load=k[:,l]*(on/b[:,l]+c)/p[:,l]
                y=np.where(follow,Y,np.nan)
                reach=max(_cuts(abs(load),mass,y,rec.predictions[0][:,l],.05),_reach(mass/(a[:,l]*p[:,l]),mass,y,.05))
                ref=on/b[:,l]*k[:,l]/p[:,l]*e1
                shared=np.nan_to_num(ref+c*k[:,l]/p[:,l]*e0)
                exact=np.nan_to_num(ref+c*ko/j*e0)
                response=on/b[:,l]*(u[:,l]-h(u[:,l]))*(R-p[:,l])+c*(v-h(v))*(R-j)
                V=np.array([np.sum(x[follow]**2) for x in [shared,exact,exact+response]])
                parts+=np.maximum(0,(reach/Z)**2-V)/n**2
            assert np.isclose(T,parts[0],atol=1e-13)
            row=frame[(frame.estimand==name)&(frame.gamma==gam)].iloc[0]
            limits=[(row.ci_lower,row.ci_upper)]+[replace(e,scale='difference',bounds=None,skew_interval=True,variance=e._default_variance()+x,components=None,_record=None)._interval_limits(.05,0.) for x in parts]
            if s.converged and o.converged and not paf and abs(T-parts[1])>.05*(T+e.variance):
                print('difference',i,gam,row.interval_status,'base V',e.variance,'T',parts,'covers',[(l<=true<=hi) for l,hi in limits],flush=True)
            yield [gam,name[:3],int(row.interval_status=='targeted'),int(s.converged and o.converged),*[int(l<=true<=h_) for l,h_ in limits],int(T>0),abs(ko/j-k[ix]/p[ix]).max(),abs(T-parts[1])/(T+e.variance),int(sum(R*(A==1)*(W==4))<=2)]
if __name__=='__main__':
    out=[]
    for i in range(int(sys.argv[1])):
        try: out.extend(list(trial(i)))
        except Exception as x:
            if i==0:raise
            print(i,type(x),str(x)[:80]);continue
        if i in (0,99) or i+1==int(sys.argv[1]):
            df=pd.DataFrame(out)
            print(i+1,df.groupby([0,1]).mean().to_string(),flush=True)
            print('converged',df[df[3]==1].groupby([0,1])[4].agg(['size','mean']),df[df[3]==1].groupby([0,1])[5].mean());print('max T change',df[10].max(),flush=True)
