"""Finding 9. The one-pass prototype of est.py with the library's conventions: Q_r is fitted on the untruncated mechanism, the
tilt starts from the untruncated logit, and the bounded score is solved (solve_bounded_mechanism on the reduced columns).
python ref9.py draws first_seed law outcome learner size [glm|wrong] ; same draws as est.py. MODE old: est.one unchanged; index: Q_r design raw; new: all."""
import sys,est as E,fixed as F,measure as M,numpy as np,warnings
from multiprocessing import Pool
from scipy.special import expit,logit
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.estimators import DRTMLE
from cleverly.fluctuation.mechanism import solve_bounded_mechanism
def new(A,y,span,phi,q,g,T,k,se=False,g_lo=None,out=None):
    n=len(A);I=[1-A,A];lo=g_lo or 5/(np.sqrt(n)*np.log(n));raw=g;R=[1-raw,raw];gb=np.clip(g,lo,1-lo);G=[1-gb,gb]
    obs=lambda h:np.where((A==1)[:,None],h[1],h[0]);oq=lambda q:np.where(A==1,q[1],q[0]);h8=lambda G:[-phi/G[0][:,None],phi/G[1][:,None]]
    h=h8(G);mv=E.span_fit(y,oq(q),obs(h),h);qs=[q[a]+mv[a] for a in(0,1)]
    Qr=[np.column_stack([M.reduced(k)["reduced_outcome_learner"].fit(R[a][I[a]==1,None],(phi[:,j]*(y-expit(qs[a])))[I[a]==1]).predict(R[a][:,None]) for j in range(phi.shape[1])]) for a in(0,1)]
    H=np.column_stack([-Qr[0]/G[0][:,None],Qr[1]/G[1][:,None]]);s=np.sqrt((H**2).mean(0));s[s==0]=1
    U,d,_=np.linalg.svd(H/s,full_matrices=False);U=U[:,d>1e-9*max(d[0],1e-300)]*np.sqrt(n)
    sol=solve_bounded_mechanism(A,raw,U,np.ones(n),bounds=(lo,1-lo));gs=np.clip(sol.propensity,lo,1-lo);Gs=[1-gs,gs];h=h8(Gs);h10=[]
    for a in(0,1):
        x=expit(qs[a])[:,None];L=M.reduced(k);g1=np.clip(L["reduced_treatment_learner"].fit(x,I[a]).predict_proba(x)[:,1],lo,1-lo)
        h10.append(np.column_stack([L["reduced_mechanism_residual_learner"].fit(x,phi[:,j]*(I[a]-Gs[a])/Gs[a]).predict(x) for j in range(phi.shape[1])])/g1[:,None])
    Z=np.zeros_like(phi);both=[np.column_stack([h[0],h10[0],Z]),np.column_stack([h[1],Z,h10[1]])];mv=E.span_fit(y,oq(qs),obs(both),both);qs=[qs[a]+mv[a] for a in(0,1)]
    Q=[expit(v) for v in qs];t=Q[1]-Q[0];Mi=np.linalg.inv(phi.T@phi/n);b=Mi@(phi.T@t/n);r=(y-np.where(A==1,Q[1],Q[0]))[:,None];D=phi*(t-phi@b)[:,None]
    for a,sg in((0,-1),(1,1)): i=I[a][:,None];D=D+sg*(phi*i/Gs[a][:,None]*r-Qr[a]/G[a][:,None]*(i-Gs[a][:,None])-i*h10[a]*r)
    if out is not None: out.update(clip0=int(((raw<lo)|(raw>1-lo)).sum()),atbound=int(((gs<=lo)|(gs>=1-lo)).sum()),conv=sol.converged,score=float(abs(U.T@(A-gs)).max()/n),mean=float(abs(D.mean(0)/D.std(0)).max()))
    if se: return b*span,(D@Mi).std(0,ddof=1)/np.sqrt(n)*span
    return T@b*span
def go(t):
    law,out,k,n,s,wrong=t;f,_=M.draw(law,out,n,np.random.default_rng([s,n]));warnings.simplefilter("ignore");cov=["V","W"] if law in M.TWO else ["age","sex","W"];A,y,span,phi,q,_,T=F.prep(f,law,out);X=f[cov].to_numpy(float);o={};inf={}
    for eps in(0.,1e-12,1e-6):
        J=E.Jit([0] if wrong else None,eps);g=J.fit(X,A).predict_proba(X)[:,1];o["old",eps]=E.one(A,y,span,phi,q,g,T,k);o["new",eps]=new(A,y,span,phi,q,g,T,k,out=inf if eps==0 else None)
        if eps==0:
            r=DRTMLE(outcome_learner=LogisticRegression(C=np.inf,max_iter=2000) if out=="binary" else LinearRegression(),treatment_learner=J,cross_fit=False,simultaneous=False,random_state=0,guard=(),effect_modification=M.EffectModification(M.Linear(M.MOD(law)),M.Modifiers(M.MOD(law)),"difference")).fit(f,outcome="Y",treatment="A",covariates=cov).single();Es=list(r.estimates.values());o["tmle",0.]=np.array([e.psi for e in Es]);o["se"]=np.array([e.plugin_std_error for e in Es])
    return o,inf
if __name__=="__main__":
    m,s0=map(int,sys.argv[1:3]);law,out,k=sys.argv[3:6];n=int(sys.argv[6]);wr=sys.argv[7:]==["wrong"];b=M.truth(out,law);z=lambda v:" ".join(f"{x:.2f}" for x in v);e=lambda v:" ".join(f"{x:.0e}" for x in v)
    with Pool(2) as p: X=list(p.imap_unordered(go,[(law,out,k,n,s0+s,wr) for s in range(m)],2))
    R=[a for a,_ in X];S=np.array([o["tmle",0.] for o in R]).std(0);I=[i for _,i in X]
    print(law,out,k,n,sys.argv[7:],f"draws {m}: clipped before the tilt in {sum(i['clip0']>0 for i in I)} draws, at the bound after in {sum(i['atbound']>0 for i in I)}, bounded solve converged {sum(i['conv'] for i in I)}, largest score {max(i['score'] for i in I):.0e}, largest curve mean/SD {max(i['mean'] for i in I):.0e}")
    d=np.array([abs(o['new',0.]-o['old',0.])/o['se'] for o in R]);print("   new against old point, SE: median",e(np.median(d,0)),"max",e(d.max(0)),"draws above 1e-8:",int((d.max(1)>1e-8).sum()))
    for nm in("tmle","old","new"):
        d=np.array([o[nm,0.] for o in R])-b;print("  ",nm,"bias/sd",z(d.mean(0)/d.std(0)),"rmse/tmle sd",z(np.sqrt((d**2).mean(0))/S),*[f"| move at {q:g} max "+e(np.array([abs(o[nm,q]-o[nm,0.])/o["se"] for o in R]).max(0)) for q in((1e-12,1e-6) if nm!="tmle" else ())],flush=True)
