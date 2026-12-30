from fits import *
from cleverly.inference._hidden import _cuts,_reach
def trial(i,n,g,w,rate,risk):
    rng=np.random.default_rng([35214,i]);W=rng.binomial(1,w,n);A=rng.binomial(1,g,n)
    P=np.array([[.9,.9],[.9,rate]]);Q=np.array([[.05,.05],[.05,risk]])
    R=rng.binomial(1,P[A,W]);Y=np.where(R,rng.binomial(1,Q[A,W]),np.nan)
    f=TMLE(outcome_learner=IX(),treatment_learner=LR(),missingness_learner=IX(),cross_fit=False,simultaneous=False,random_state=0,estimands=("ey0","ey_obs","paf","par")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W,R=R)),delta="R",outcome="Y",treatment="A",covariates=["W"]).single()
    rec=next(v for m,v in f.estimates.items() if m.startswith(('ey0','ey[')))._record
    I=TiltInputs(f,f.repeats[0]);b=I.propensity(next(x for x in f.repeats[0].fluctuations if x!='natural_course'))
    a=LR().fit(W[:,None],A).predict_proba(W[:,None]);ix=(np.arange(n),A)
    EST.clear();row=missingness_tilt(f,[2.],estimands=['par']).to_frame().iloc[0]
    es,cap=EST[2.];s,o=cap['a'],cap['n'];e=es['par']
    t=np.exp(2);h=lambda u:t*u/(1+(t-1)*u)
    u,p=s.outcome,s.mechanism;k=p+(1-p)*t/(1+(t-1)*u)**2
    L=P*Q+(1-P)*h(Q);true=g*w*(L[1,1]-L[0,1])
    T=observed_mean(A,R.astype(bool),Y,0,a,b*p,a*p,p,Y-u[ix],Y-o.outcome[ix],rec.predictions[0],-1,1,k)
    cell=(W*A*R)==1;m=cell.sum();all1=m>0 and np.all(Y[cell]==1)
    extra=0
    if all1 and rec.predictions[0][W==1,1].min()>rec.predictions[0][W==0,1].max():
        q=1-.025**(1/m)
        sec=p[:,1]+(1-p[:,1])/(1+(t-1)*(1-q))
        mass=(a[:,1]*W*sec).mean()
        res=(Y-o.outcome[ix])*k[ix]/p[ix]
        extra=max(0,(mass*q/Z)**2-np.nansum(res[A==1]**2)/n**2)
    def ci(v):
        l,h=replace(e,scale='difference',bounds=None,skew_interval=True,variance=e._default_variance()+v,components=None,_record=None)._interval_limits(.05,0.)
        return int(l<=true<=h)
    return [int(row.interval_status=='targeted'),int(s.converged and o.converged),int(row.ci_lower<=true<=row.ci_upper),ci(T),ci(max(T,extra)),int(all1),int(m==0)]
if __name__=='__main__':
    out=[]
    for i in range(int(sys.argv[1])):
        out.append(trial(i,1200,.4,.30,.01,.27))
        if i in [49,199] or i+1==int(sys.argv[1]):
            d=pd.DataFrame(out)
            print(i+1,d.sum(),d.groupby([0,1,5,6])[[2,3,4]].agg(['size','sum']).to_string(),flush=True)
