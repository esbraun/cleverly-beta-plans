"""Finding 2 of the repeat: the cell `two_stochastic` with the added variance from regressions with the noise covariates and from the residuals of both
nodes, in place of cell means and the outcome residual alone. The regressions of the fit are run again outside it; `curve` is the largest relative
gap between the rebuilt curve and the package's, per fit. cell: evidence/pilot_two_stochastic.py's calculation. Argument: fits."""
from pathlib import Path
import sys,warnings;warnings.filterwarnings("ignore")
H_=Path(__file__).resolve().parent;sys.path[:0]=[str(H_),str(H_.parent/"evidence")]
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from pilot_two_stochastic import N,G,P1,P0,RISK,pr,X,LTMLE,DynamicRegimen,Stochastic,LogisticRegression,LinearRegression,DummyClassifier
from hidden_variance import added,group_reach,Z
def one(i):
    rng=np.random.default_rng([334,9,i]);A=rng.binomial(1,G,(N,2));a,b=A.T;Y=rng.binomial(1,RISK[a,b]).astype(float);w=lambda p:np.outer([1-p[0],p[0]],[1-p[1],p[1]]);tr=float(((w(P1)-w(P0))*RISK).sum())
    f=pd.DataFrame(dict(W=rng.normal(size=N),L1=rng.normal(size=N),A0=a,A1=b,Y=Y));st=lambda p,nm:DynamicRegimen(nm,tuple(Stochastic(lambda h,u=u:np.tile([1-u,u],(len(h),1)),f"{nm}{k}",density_kind="known") for k,u in enumerate(p)),rule_kind="known")
    r=LTMLE({"one":st(P1,"one"),"zero":st(P0,"zero")},reference="zero",n_folds=1,simultaneous=False,random_state=0,outcome_learner=X(LogisticRegression(C=1e6,max_iter=1000)),pseudo_learner=X(LinearRegression()),treatment_learner=DummyClassifier()).fit(f,outcome="Y",treatment=("A0","A1"),baseline=("W",),time_varying=((),("L1",)))
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if e.components is None or not e.supplies_inference: return (np.nan,)*9
    q=X(LogisticRegression(C=1e6,max_iter=1000)).fit(np.column_stack([f.W,f.L1,a,b]),Y);q2=lambda x,z:q.predict_proba(np.column_stack([f.W,f.L1,x,z]))[:,1];O=np.ones(N);h=a.mean(),b.mean();h0,h1=pr(h[0],a),pr(h[1],b)
    at2={(x,z):q2(x*O,z*O) for x in(0,1) for z in(0,1)};ob=np.where(a==1,np.where(b==1,at2[1,1],at2[1,0]),np.where(b==1,at2[0,1],at2[0,0]));res=Y-ob;m2={};q1={};cur={}
    for P in(P1,P0):
        m=(1-P[1])*np.where(a==1,at2[1,0],at2[0,0])+P[1]*np.where(a==1,at2[1,1],at2[0,1]);l=X(LinearRegression()).fit(np.column_stack([f.W,a]),m);m2[P]=m;q1[P]=[l.predict(np.column_stack([f.W,x*O])) for x in(0,1)]
        c=pr(P[0],a)/h0;cur[P]=c*pr(P[1],b)/h1*res+c*(m-np.where(a==1,q1[P][1],q1[P][0]))+(1-P[0])*q1[P][0]+P[0]*q1[P][1]
    d=cur[P1]-cur[P0];d=d-d.mean();ic=np.asarray(e.influence_curve);ic=ic-ic.mean();gap=float(min(np.std(ic-d),np.std(ic+d))/np.std(ic))
    yb=np.array([[Y[(a==x)&(b==z)].mean() for z in(0,1)] for x in(0,1)]);cres=Y-yb[a,b]
    def groups(fit):
        gr=[];rs=res if fit else cres;last=ob if fit else yb[a,b]
        for l in(0,1):
            u=pr(P1[0],l)-pr(P0[0],l);F=P1 if u>0 else P0;at=a==l;c=np.where(at,abs(u)/pr(h[0],l),0);H=c*pr(F[1],b)/h1;e_=H*rs+(c*(m2[F]-q1[F][l]) if fit else 0)
            gr.append(dict(node=1,sign=np.sign(u),e=e_,mass=abs(u)*O,g=pr(h[0],l),y=np.where(at,Y,np.nan),H=H,Q=q1[F][l] if fit else np.full(N,yb[l]@[1-F[1],F[1]]),last=last))
            u=pr(P1[1],l)-pr(P0[1],l);m=np.minimum(pr(P1[0],a),pr(P0[0],a))/h0*abs(u);at=b==l
            gr.append(dict(node=2,sign=np.sign(u),e=np.where(at,m/pr(h[1],l)*rs,0),mass=m,g=pr(h[1],l),y=np.where(at,Y,np.nan),Q=np.where(a==1,at2[1,l],at2[0,l]) if fit else yb[a,l]))
        return gr
    plain=lambda gr:sum(max(0,(group_reach(**{k:v for k,v in x.items() if k not in("node","sign","e")},n=N)/Z)**2-np.sum(x["e"]**2)/N**2) for x in gr)
    B=replace(e,components=None,skew_interval=True);c=lambda z:float(z.ci[0]<=tr<=z.ci[1]);C,F=groups(0),groups(1);v=[plain(C),added(C,N),plain(F),added(F,N)]
    return c(e),c(B),*[c(replace(B,variance=e.variance+x)) for x in v],np.sqrt(1+v[1]/e.variance),np.sqrt(1+v[3]/e.variance),gap
if __name__=="__main__":
    with get_context("spawn").Pool(4) as p:D=pd.DataFrame(p.map(one,range(int(sys.argv[1])),chunksize=10),columns="mover none plain_cell rev9_cell plain_fitted rev9_fitted se_cell se_fitted curve".split())
    print(len(D),D.mean().round(4).to_dict(),"largest curve gap %.4f"%D.curve.max())
