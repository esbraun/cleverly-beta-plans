"""Package fits (X334's build) of `paf` and `par` with missing outcomes, both `supported` there. today; none = skew-widened t; rev9 = the natural-course
record as plan rev 9 and paf.py build it (one residual, the stored chance as the policy's chance); two = the repair: the treatment chance apart from
the chance to be observed, and each residual with its own load, summed before squaring. Arguments: fits."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"../../evidence"))
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from scipy import stats
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.inference._hidden import _cuts,_reach
from ratio_hidden import hidden
LR=lambda:LogisticRegression(C=1e6,max_iter=500);Z=stats.norm.ppf(.975)
#   rows, chance of treatment, risk untreated and treated, chance to be observed untreated and treated (at W of 1: .2 less)
L=[(3000,.04,.05,.05,.9,.7),(4000,.03,.05,.15,.9,.7),(3000,.3,.1,.2,.9,.7),(4000,.04,.03,.08,.95,.5)]
def one(a):
    k,i=a;n,g,q0,q1,r0,r1=L[k];r=np.random.default_rng([3534,k,i]);W=r.binomial(1,.5,n);A=r.binomial(1,g,n);R=r.binomial(1,np.where(A==1,r1,r0)-.2*W);Y=np.where(R==1,r.binomial(1,np.where(A==1,q1,q0)*(1+.6*W-.3)),np.nan);t1,t0=q1,q0;to=g*q1+(1-g)*q0
    try: E=TMLE(outcome_learner=LR(),treatment_learner=LR(),missingness_learner=LR(),cross_fit=False,simultaneous=False,random_state=0,estimands=("ey0","ey_obs","paf","par")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W,R=R)),delta="R",outcome="Y",treatment="A",covariates=["W"]).single().estimates
    except Exception as x: return [(k,s,type(x).__name__,*[np.nan]*11) for s in("paf","par")]
    e0=next(v for m,v in E.items() if m.startswith("ey0") or m.startswith("ey["));eo=E["ey_obs"];rec=e0._record;nd=rec.population.nodes[0];p0,po=e0.psi,eo.psi
    D=np.column_stack([A,W]);gh=LR().fit(W[:,None],A).predict_proba(W[:,None])[:,1];mR=LR().fit(D,R);pi=np.column_stack([mR.predict_proba(np.column_stack([np.full(n,b),W]))[:,1] for b in(0,1)]);G=np.column_stack([1-gh,gh]);off=abs(G*pi/nd.raw-1).max()
    ico=np.asarray(eo.influence_curve);res=np.full(n,np.nan);resa=np.nan_to_num(np.asarray(rec.residuals[0]),nan=0.);obs=R==1
    res=np.where(obs,0.,0.)
    for w in(0,1):
        for b in(0,1):
            c=(W==w)&(A==b);m=c&~obs
            if not m.any() or not (c&obs).any(): return [(k,s,"empty cell",*[np.nan]*11) for s in("paf","par")]
            res[c&obs]=Y[c&obs]-(ico[m][0]+po)
    chk=np.abs((ico[obs]-0)-( [ (ico[(W==w)&(A==b)&~obs][0]) for w,b in zip(W[obs],A[obs]) ]+res[obs]/pi[np.arange(n),A][obs])).max()
    pred=rec.predictions[0];out=[]
    for s,t,b1,b0 in(("paf",1-t0/to,-1/po,p0/po**2),("par",to-t0,-1.,1.)):
        T=0.;e=next(v for m,v in E.items() if m.startswith(s))
        for b in(0,1):
            mass=abs(b1*(b==0)+b0*G[:,b]);l1=b1*(b==0)/nd.bounded[:,b];l0=b0/pi[:,b];f=(A==b)&obs;y=np.where(f,Y,np.nan);h=np.where(f,l1*resa+l0*res,0.);c=abs(l1+l0);q=_cuts(c,mass,y,pred[:,b],.05);T+=max(0.,(q/n/Z)**2-(h**2).sum()/n**2)
        Q=pred;nat=replace(rec,chances=(nd.raw,),residuals=(np.where(obs,Y-Q[np.arange(n),nd.taken],0.),));T9=hidden(rec,nat,b1,b0,natural=True)
        P=lambda h:replace(e,scale="difference",bounds=None,skew_interval=True,variance=e._default_variance()+h,components=None,_record=None)._interval_limits(.05,0.);M=lambda z:(float(z[0]>t),float(z[1]<t))
        out.append((k,s,e.support.label+("" if e.supplies_inference else " withheld"),*M(e.plugin_interval),*M(P(0.)),*M(P(T9)),*M(P(T)),np.sqrt((e._default_variance()+T9)/(e._default_variance()+T)),max(off,chk),float(T>0)))
    return out
if __name__=="__main__":
    c=["today","none","rev9","two"]
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame([x for y in P.map(one,[(k,i) for k in range(len(L)) for i in range(int(sys.argv[1]))],chunksize=10) for x in y],columns=["k","s","label"]+[a+b for a in c for b in("_l","_h")]+["f","chk","added"])
    for (k,s),g in D.groupby(["k","s"],sort=False):
        f=g.dropna();print(L[k],s,len(f),"of",len(g),g.label.value_counts().to_dict(),"|"," | ".join("%s %.3f (%.3f, %.3f)"%(a,1-f[a+"_l"].mean()-f[a+"_h"].mean(),f[a+"_l"].mean(),f[a+"_h"].mean()) for a in c),"| SE of rev9 over two: 5%% %.3f, median %.3f, 95%% %.3f | part added %.2f | curve rebuilt to %.0e"%(*f.f.quantile([.05,.5,.95]),f.added.mean(),f.chk.max()))
