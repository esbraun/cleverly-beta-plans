"""One-step solver on arm means: clip after every step (now, plan, resid) against clip on the start only (start, residstart)."""
import sys; sys.path.insert(0,"check"); import numpy as np, rules, time; from rules import *
import cleverly.fluctuation.one_step as os_, inspect
fn=os_.solve_one_step; AP=os_.apply_logistic; ON=[False]
def ap(*a,**k):
    if not ON[0]: return AP(*a,**k)
    o=PAIR[:]; PAIR[:]=(1e-14,1-1e-14)
    try: return AP(*a,**k)
    finally: PAIR[:]=o
os_.apply_logistic=ap; R=("now","plan","resid","start","residstart","tiny")
def one(Y,A,Q,G,rule):
    n=len(Y); A=A.astype(int); i=np.arange(n); g=[A==0,A==1]; ON[0]=rule.endswith("start")
    PAIR[:]={"now":(5e-4,1-5e-4),"tiny":(1e-9,1-1e-9)}.get(rule) or (resid_pair(Y,Q[i,A],g) if rule.startswith("resid") else plan_pair(Y,g))
    H=np.c_[(1-A)/(1-G),A/G]; arms={0.:np.c_[1/(1-G),0*G],1.:np.c_[0*G,1/G]}
    F=fn(Y,InitialFit(Q[i,A],{0.:Q[:,0],1.:Q[:,1]}),Submodel(observed=H,arms=arms,names=("a","b"),group="mean"),np.ones(n),alpha=.9995,warn=False)
    q=np.c_[F.targeted.arms[0.],F.targeted.arms[1.]]; ic=np.c_[H[:,0]*(Y-q[:,0])+q[:,0],H[:,1]*(Y-q[:,1])+q[:,1]]; d=ic[:,1]-ic[:,0]; s=n**.5
    return [q[:,0].mean(),ic[:,0].std()/s,q[:,1].mean(),ic[:,1].std()/s,(q[:,1]-q[:,0]).mean(),d.std()/s,float(F.converged)]
mode,n,lim=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); Z=[]; t=time.time(); s=0
from sklearn.neighbors import KNeighborsClassifier as KC
while time.time()-t<lim:
    q=np.random.default_rng(s); s+=1
    if mode=="b1": w=(q.random(n)<.5)*1.; a=(q.random(n)<.3+.4*w)*1.; p=np.where(w>0,1-2e-4,2e-4); y=(q.random(n)<p)*1.; Q=np.c_[p,p]; G=np.full(n,.5); T=[.5,.5,0]
    elif mode=="cost": w=np.clip(q.normal(size=n),-3,3); a=(q.random(n)<expit(w))*1.; m=lambda a:np.exp(6.5+1.2*w+.4*a)/1e6; y=np.minimum(m(a)*q.gamma(2,.5,n),1); Q=np.c_[m(0.),m(1.)]; G=np.full(n,.5); u=np.clip(np.random.default_rng(3).normal(size=10**6),-3,3); T=[np.exp(6.5+1.2*u+.4*b).mean()/1e6 for b in (0,1)]; T.append(T[1]-T[0])
    else:
        w=np.clip(q.normal(size=n),-3,3); G=expit(w); a=(q.random(n)<G)*1.; m=lambda b:np.minimum((.005,.05)[b]*np.exp(.9*w-.4),.9); M=np.c_[m(0),m(1)]; y=(q.random(n)<M[np.arange(n),a.astype(int)])*1.; X=np.c_[3*a,w,q.normal(size=(n,2))]; f=q.permutation(n)%2; Q=np.zeros((n,2)); T=[M[:,0].mean(),M[:,1].mean(),(M[:,1]-M[:,0]).mean()]; G=np.clip(G,.02,.98)
        for k in (0,1):
            c=KC(1).fit(X[f!=k],y[f!=k])
            for b in (0,1): Xb=X[f==k].copy(); Xb[:,0]=3*b; Q[f==k,b]=c.predict_proba(Xb)[:,1]
    Z.append([one(y,a,Q,G,r_) for r_ in R])
print(mode,n,len(Z)); table(Z,T,R)
