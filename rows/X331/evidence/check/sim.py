"""python sim.py OUT.csv SECONDS SEED0 'config' ; config = comma list of learner:shape:c:g:n:p:V:base
shape const|w1|std ; g std or number ; base std|flat"""
import os,sys,time
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from scipy.special import expit, logit
from scipy.stats import norm
Z=norm.ppf(.975)
def blip(shape,c,w): return {"const":c+0*w,"w1":c*w,"std":.1*c+c*w,"pos":c*(1+.33*w)}[shape]
def law(a,x,shape,c,base):
    e=.2+.5*x[:,0]-.3*x[:,1] if base=="std" else 0*x[:,0]
    return expit(e+a*blip(shape,c,x[:,0]))
def draw(rng,n,p,shape,c,g,base):
    x=np.column_stack([rng.uniform(-1,1,n),rng.binomial(1,.5,n).astype(float),rng.normal(size=(n,p-2))])
    gg=expit(.3*x[:,0]-.2*x[:,1]) if g=="std" else np.full(n,float(g))
    a=(rng.random(n)<gg).astype(float); y=(rng.random(n)<law(a,x,shape,c,base)).astype(float)
    return x,gg,a,y
def truth(shape,c,base):
    w=np.linspace(-1,1,40001); t=np.zeros(3)
    for v in (0.,1.):
        x=np.column_stack([w,v+0*w]); q=[law(k,x,shape,c,base) for k in (0.,1.)]
        for j,f in enumerate((np.maximum(*q),q[0],q[1])): t[j]+=np.trapezoid(f,w)/4
    return t
def fits(D,y,M):
    """logistic coefs for each column of mask M (n x V), Newton; also loglik and inverse information"""
    n,k=D.shape; V=M.shape[1]; B=np.zeros((k,V)); DD=(D[:,:,None]*D[:,None,:]).reshape(n,-1)
    for it in range(12):
        q=expit(D@B); H=((q*(1-q)*M).T@DD).reshape(V,k,k)+1e-9*np.eye(k); s=D.T@(M*(y[:,None]-q))
        st=np.linalg.solve(H,s.T[:,:,None])[:,:,0].T; B+=st
        if abs(st).max()<1e-7: break
    e=D@B; ll=(M*(y[:,None]*e-np.logaddexp(0,e))).sum(0)
    return B,ll,H
def learn(kind,x,a,y,M):
    n,V=M.shape; one=np.ones((n,1))
    if kind in ("pre1","pre2"):       # arm means; keep the treatment only if the training statistic passes
        n1=M.T@a; n0=M.sum(0)-n1; m1=M.T@(a*y)/n1; m0=M.T@((1-a)*y)/n0; m=M.T@y/M.sum(0)
        t=(m1-m0)/np.sqrt(m1*(1-m1)/n1+m0*(1-m0)/n0)
        keep=t>2 if kind=="pre1" else abs(t)>1.96
        return np.broadcast_to(np.where(keep,m0,m),(n,V)),np.broadcast_to(np.where(keep,m1,m),(n,V))
    D0=np.column_stack([one,x]); D1=np.column_stack([D0,a]); D2=np.column_stack([D0,a[:,None]*D0]); k=D0.shape[1]
    def arms(j,B):
        e0=D0@B[:k]; return e0,(e0 if j==0 else e0+B[k] if j==1 else e0+D0@B[k:])
    if kind=="main": E=arms(2,fits(D2,y,M)[0])
    elif kind=="amain": E=arms(1,fits(D1,y,M)[0])
    else:
        c={"aic":2.,"bic":np.log(M.sum(0).mean())}[kind]
        F=[fits(D,y,M) for D in (D0,D1,D2)]; crit=np.array([f[1]*2-c*d for f,d in zip(F,(k,k+1,2*k))]); pick=crit.argmax(0)
        A=[arms(j,f[0]) for j,f in enumerate(F)]
        E=[np.column_stack([A[pick[v]][h][:,v] for v in range(V)]) for h in (0,1)]
    return expit(E[0]),expit(E[1])
def mean_of(rule,q0,q1,g,a,y,at,V,size):
    q=np.clip(np.where(rule,q1,q0),1e-4,1-1e-4); eta=logit(q); hd=1/np.where(rule,g,1-g); h=(a==rule)*hd; w=len(y)/(V*size[at]); eps=0.
    for _ in range(30):
        q=expit(eta+eps*hd); s=np.sum(w*h*(y-q))/np.sum(w*h*hd*q*(1-q)); eps+=s
        if abs(s)<1e-11: break
    q=expit(eta+eps*hd); f=np.bincount(at,q,V)/size
    return f.mean(),(h*(y-q)+q-f[at])/size[at]/V
def one(rng,cfg,tr):
    kind,shape,c,g,n,p,V,base=cfg
    x,gg,a,y=draw(rng,n,p,shape,c,g,base); at=rng.permutation(n)%V; M=(at[:,None]!=np.arange(V)).astype(float)
    q0,q1=learn(kind,x,a,y,M); b=q1-q0; R=np.arange(n); size=np.bincount(at,minlength=V)
    rule=b[R,at]>1e-12
    P=[mean_of(r,q0[R,at],q1[R,at],gg,a,y,at,V,size) for r in (rule,np.zeros(n,bool),np.ones(n,bool))]
    m=b.mean(1); s=np.sqrt(((b-m[:,None])**2).sum(1)); 
    r=abs(m)/np.where(s>1e-12,s,1); tail=np.where(s>1e-12,norm.cdf(-r),np.where(abs(m)>1e-12,0.,.5))
    hat=np.mean(abs(m)*tail); U=2*tail.mean()
    tb=law(1.,x,shape,c,base)-law(0.,x,shape,c,base); lost=np.mean(abs(tb)[:,None]*((b>1e-12)!=(tb>0)[:,None]))
    psi,se=P[0][0],np.sqrt(np.sum(P[0][1]**2)); sl=1/(psi*(1-psi))
    lo,hi=expit(logit(psi)-Z*se*sl),expit(logit(psi)+Z*se*sl)
    out=dict(psi=psi,se=se,hat=hat,U=U,regret=lost,share1=rule.mean(),n_follow=(a==rule).sum(),
      today=lo<tr[0]<hi,ext=lo<tr[0]<hi+hat,sym=abs(psi-tr[0])<Z*se,symext=-hat<tr[0]*0+ (psi+Z*se-tr[0]) and psi-Z*se<tr[0],
      low_miss=tr[0]<lo,high_miss=tr[0]>hi+hat)
    for j in (1,2):
        d=P[0][0]-P[j][0]; sd=np.sqrt(np.sum((P[0][1]-P[j][1])**2)); t=tr[0]-tr[j]
        if sd<1e-9: out|={f"d{j}":0.,f"sd{j}":0.,f"today{j}":np.nan,f"ext{j}":np.nan}; continue
        out|={f"d{j}":d,f"sd{j}":sd,f"today{j}":float(abs(d-t)<Z*sd),f"ext{j}":float(d-Z*sd<t<d+Z*sd+hat)}
    out["symext"]=(psi-Z*se<tr[0]<psi+Z*se+hat)
    return out
def parse(s):
    k,sh,c,g,n,p,V,b=s.split(":"); return (k,sh,float(c),g,int(n),int(p),int(V),b)
if __name__=="__main__":
    out,sec,seed0,cf=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4].split(",")
    for i,s in enumerate(cf):
        cfg=parse(s); tr=truth(cfg[1],cfg[2],cfg[7]); t0=time.time(); rows=[]; k=0
        while time.time()-t0<sec/len(cf):
            for _ in range(20): rows.append(one(np.random.default_rng([seed0,i,k]),cfg,tr)); k+=1
        d=pd.DataFrame(rows).astype(float); d["cfg"]=s; d.to_csv(out,mode="a",header=not os.path.exists(out),index=False)
