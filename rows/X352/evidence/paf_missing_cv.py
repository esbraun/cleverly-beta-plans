"""Cross-fitted package fits (X334's build, 10 folds) of `par` and `paf` with missing outcomes, at the laws of paf_tilt.py. The regressions, the bounded
treatment chance and the chance to be observed of both means come from the library (`TiltInputs`). today; none = skew-widened t; one = the record of plan
rev 9; two = `observed_mean` of ratio_hidden.py. Arguments: fits, then the laws."""
import sys
from paf_tilt import *
from cleverly.sensitivity._tilt_targeting import TiltInputs
def fit(a):
    k,i=a;n,g,q0,q1,r0,r1=L[k];r=np.random.default_rng([3536,k,i]);W=r.binomial(1,.5,n);A=r.binomial(1,g,n);R=r.binomial(1,np.where(A==1,r1,r0)-.2*W);Y=np.where(R==1,r.binomial(1,np.where(A==1,q1,q0)*(.7+.6*W)),np.nan)
    try: f=TMLE(outcome_learner=IX(),treatment_learner=LR(),missingness_learner=IX(),cross_fit=True,simultaneous=False,random_state=0,estimands=("ey0","ey_obs","paf","par")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W,R=R)),delta="R",outcome="Y",treatment="A",covariates=["W"]).single()
    except Exception as x: return [(k,s,type(x).__name__,*[np.nan]*11) for s in("paf","par")]
    E=f.estimates;e0=next(v for m,v in E.items() if m.startswith("ey0") or m.startswith("ey["));eo=E["ey_obs"];rec=e0._record;nd=rec.population.nodes[0];I=TiltInputs(f,f.repeats[0]);row=np.arange(n);obs=R==1;yy=np.nan_to_num(Y);S=I.mechanism;G=nd.raw/S
    grp=next(x for x in f.repeats[0].fluctuations if x!="natural_course");q1_,q0_=I.regression(grp),I.regression("natural_course");e1,eN=np.where(obs,yy-q1_[row,A],0.),np.where(obs,yy-q0_[row,A],0.);p0,po=e0.psi,eo.psi
    chk=max(abs(np.nan_to_num(rec.residuals[0])-e1).max(),abs(q0_[row,A]+eN/S[row,A]-po-eo.influence_curve).max(),abs(G.sum(1)-1).max())
    to=g*q1+(1-g)*q0;out=[]
    for nm,t,b1,b0 in(("paf",1-q0/to,-1/po,p0/po**2),("par",to-q0,-1.,1.)):
        e=next(v for m,v in E.items() if m.startswith(nm));T=observed_mean(A,obs,Y,0,G,nd.bounded,nd.raw,S,e1,eN,rec.predictions[0],b1,b0);T9=hidden(rec,replace(rec,chances=(nd.raw,),residuals=(np.where(obs,yy-rec.predictions[0][row,A],0.),)),b1,b0,natural=True)
        P=lambda h:replace(e,scale="difference",bounds=None,skew_interval=True,variance=e._default_variance()+h,components=None,_record=None)._interval_limits(.05,0.);M=lambda z:(float(z[0]>t),float(z[1]<t));z=P(T);w=e.plugin_interval
        out.append((k,nm,e.support.label+("" if e.supplies_inference else " withheld"),*M(w),*M(P(0.)),*M(P(T9)),*M(z),(z[1]-z[0])/(w[1]-w[0]),float(T>0),chk))
    return out
if __name__=="__main__":
    c=["today","none","one","two"];ks=[int(x) for x in sys.argv[2:]] or range(len(L))
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame([x for y in P.map(fit,[(k,i) for k in ks for i in range(int(sys.argv[1]))],chunksize=5) for x in y],columns=["k","s","label"]+[a+b for a in c for b in("_l","_h")]+["len","added","chk"])
    for (k,s),g in D.groupby(["k","s"],sort=False):
        f=g.dropna();print(L[k],s,len(f),"of",len(g),g.label.value_counts().to_dict(),"|"," | ".join("%s %.4f (%.4f, %.4f)"%(a,1-f[a+"_l"].mean()-f[a+"_h"].mean(),f[a+"_l"].mean(),f[a+"_h"].mean()) for a in c),"| length over today mean %.2f median %.2f, part added in %.3f, curve and residuals rebuilt to %.0e"%(f.len.mean(),f.len.median(),f.added.mean(),f.chk.max()))
