import sys,time
sys.path.insert(0,'plans/rows/X352/evidence')
from paf_tilt import *
from paf_missing_cv import TiltInputs
from sklearn.tree import DecisionTreeClassifier
from cells import law
def fit(seed,n,k,g,q,r,gammas):
    G,Q,P=law(n,k,g,q,r)
    rng=np.random.default_rng([381,seed])
    W=rng.integers(k,size=n);A=rng.binomial(1,g,n);R=rng.binomial(1,P[A,W])
    Y=np.where(R,rng.binomial(1,Q[A,W]),np.nan)
    tree=lambda:DecisionTreeClassifier(random_state=1)
    f=TMLE(outcome_learner=tree(),treatment_learner=tree(),missingness_learner=tree(),cross_fit=False,simultaneous=False,random_state=0,estimands=("ey0","ey_obs","paf","par")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W,R=R)),delta="R",outcome="Y",treatment="A",covariates=["W"]).single()
    names=[m for m in f.estimates if m.startswith(('par','paf'))]
    rec=next(v for m,v in f.estimates.items() if m.startswith(('ey0','ey[')))._record
    nd=rec.population.nodes[0];I=TiltInputs(f,f.repeats[0]);p=I.mechanism
    a=nd.raw/p;b=nd.bounded/p;ix=(np.arange(n),A)
    EST.clear();rep=missingness_tilt(f,gammas,estimands=names)
    count=np.bincount(2*W+A,weights=R,minlength=k*2).reshape(k,2)[W]
    for gam in gammas:
        es,cap=EST[gam];s,o=cap['a'],cap['n']
        t=np.exp(gam);m=lambda u,p:p*u+(1-p)*t*u/(1+(t-1)*u)
        K=lambda u,p:p+(1-p)*t/(1+(t-1)*u)**2
        u,p=s.outcome,s.mechanism
        base=m(u,p)[:,0].mean();obs=m(o.outcome,o.mechanism)[ix].mean()
        L=m(Q,P); arm=L[0].mean();nat=(L*G).sum()/k
        e1=Y-u[ix];e0=Y-o.outcome[ix]
        for name in names:
            e=es[name];paf=name.startswith('paf')
            d,c=(-1/obs,base/obs**2) if paf else (-1,1)
            true=1-arm/nat if paf else nat-arm
            T=observed_mean(A,R.astype(bool),Y,0,a,b*p,a*p,p,e1,e0,rec.predictions[0],d,c,K(u,p))
            H=d*np.array([1,0])+c*a
            bias=np.mean(np.sum(H*(1-p)*t*(1-t)*u*(1-u)/count/(1+(t-1)*u)**3,axis=1))
            lo,hi=replace(e,scale='difference',bounds=None,skew_interval=True,variance=e._default_variance()+T,components=None,_record=None)._interval_limits(.05,0.)
            row=rep.to_frame().query("estimand==@name and gamma==@gam").iloc[0]
            l,h=row.ci_lower,row.ci_upper
            if seed==0: print(name,gam,row.interval_status, s.converged,o.converged,count.min(),abs(a.sum(1)-1).max(),abs(u[ix]-o.outcome[ix]).max(),e.psi,true,lo,hi,bias,flush=True)
            yield (gam,name[:3],int(l<=true<=h),int(lo<=true<=hi),int(lo-max(0,bias)<=true<=hi-min(0,bias)),int(T>0),int(hi<true),int(s.converged and o.converged),int(row.interval_status=="targeted"))
if __name__=='__main__':
    start=time.time()
    pd.set_option("display.max_columns",20);pd.set_option("display.width",200);out=[]
    for i in range(int(sys.argv[1])):
        out.extend(fit(i,12000,40,.25,float(sys.argv[2]),.4,[float(x) for x in sys.argv[3:]]))
        if i in [2,19,99] or i+1==int(sys.argv[1]):
            print(i+1,time.time()-start,pd.DataFrame(out).groupby([0,1]).mean(),flush=True)
