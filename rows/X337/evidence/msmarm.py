"""Working model with design (1, a): floor pooled over rows, against the smallest floor over arms. True Q, wrong g."""
import sys; from stab import *; import stab
p0,p1,n,R=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
def rule(y): E=y.sum(); return np.inf if E==0 else y.mean()/(np.sqrt(E)*max(1,np.log(E)))
Z=[]
for s in range(R):
    r=np.random.default_rng(s); x=np.clip(r.normal(size=n),-3,3); A=(r.random(n)<ex(x))*1.; q=np.c_[np.minimum(p0*np.exp(.9*x-.4),.9),np.minimum(p1*np.exp(.9*x-.4),.9)]; Y=(r.random(n)<q[np.arange(n),A.astype(int)])*1.
    H=np.c_[np.full(n,2.),2*A]; arms={0.:np.c_[np.full(n,2.),np.zeros(n)],1.:np.full((n,2),2.)}; o=[]
    for f in (5e-4,min(5e-4,rule(Y)),min(5e-4,rule(Y[A==0]),rule(Y[A==1])),1e-9):
        B[:]=(f,.9995 if f>1e-8 else 1-1e-9); F=solve_fluctuation(Y,InitialFit(q[np.arange(n),A.astype(int)],{0.:q[:,0],1.:q[:,1]}),Submodel(observed=H,arms=arms,names=("i","a"),group="msm"),np.ones(n),alpha=.9995,warn=False)
        t=F.targeted.arms[0.]; o+=[t.mean(),((1-A)*2*(Y-F.targeted.observed)+t).std()/np.sqrt(n),F.converged]
    Z.append(o)
Z=np.array(Z,float); xx=np.clip(np.random.default_rng(5).normal(size=10**7),-3,3); Tr=np.minimum(p0*np.exp(.9*xx-.4),.9).mean()
for i,nm in enumerate(("now","pooled","by arm","tiny")): z=Z[:,3*i:3*i+3]; print(p0,p1,n,R,nm,f"low arm bias/se {(z[:,0].mean()-Tr)/z[:,1].mean():.2f} converged {z[:,2].mean():.2f}",flush=True)
