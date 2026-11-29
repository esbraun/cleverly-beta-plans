# Tensor cosine sieve (sqrt(2) cos(pi j u), j < J, of the ECDF-transformed continuous columns, fully
# crossed with the categorical cells): exact projection error of alpha0 on PL, DL, NA (treated arm)
# and DL-mtp P-smooth; and the prototype direct fit's error and D-Qwrong bias on NA (qwrong.py setup).
import numpy as np
from scipy.optimize import minimize
exec(open('riesz_proto.py').read())
exec(open('dense.py').read().split("for law,(lg,lq)")[0].replace("def bs(","def bs_q(").replace("def dense(","def dense_q("))
def cosb(u,J): return np.column_stack([np.ones_like(u)]+[np.sqrt(2)*np.cos(np.pi*j*u) for j in range(1,J)])
def cos_dense(W,ref,J,levels=(0,1)):
    T=np.einsum('ni,nj->nij',cosb(ecdf(ref[:,0],W[:,0]),J),cosb(ecdf(ref[:,1],W[:,1]),J)).reshape(len(W),-1)
    return np.column_stack([np.ones(len(W))]+[T*(W[:,2]==l)[:,None] for l in levels])
for law in ("PL","DL","NA"):
    g1=ex(LAWS[law][0]())
    for J in (3,4,5,6,8):
        T=np.einsum('ni,nj->nij',cosb(u1,J),cosb(u2,J)).reshape(len(u1),-1); q=np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
        ab=proj(q,1/g1,pw*g1); print(law,"J",J,"p",q.shape[1],"rel err",round(np.sqrt(np.sum(pw*g1*(ab-1/g1)**2)/np.sum(pw/g1)),4))
lg,lq=LAWS["NA"]; g1=ex(lg()); Q=lambda A: ex(lq(A)); Q1,Q0=Q(1),Q(0); ate=np.sum(pw*(Q1-Q0))
V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
X=lambda A: np.column_stack([np.ones_like(W1),np.full_like(W1,A),W1,W2,W3])
def nll(beta):
    s=0
    for A,pa in ((1,g1),(0,1-g1)):
        p=ex(X(A)@beta);y=Q(A); s-=np.sum(pw*pa*(y*np.log(p)+(1-y)*np.log(1-p)))
    return s
beta=minimize(nll,np.zeros(5),method='BFGS').x; Qb1,Qb0=ex(X(1)@beta),ex(X(0)@beta)
Wq=np.column_stack([W1,W2,W3]); rng=np.random.default_rng(7)
for n in (1000,2000,4000):
    for J in (4,5):
        out=[];err=[]
        for r in range(8):
            m=int(0.9*n); W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)])
            g=ex(0.2+0.5*W[:,0]-0.4*W[:,1]+1.6*W[:,0]*W[:,1]*(2*W[:,2]-1)); A=rng.binomial(1,g)
            Bs=cos_dense(W,W,J); Bq=cos_dense(Wq,W,J); b=0
            for arm,pa,Qbar,Qt in ((1,g1,Qb1,Q1),(0,1-g1,Qb0,Q0)):
                ah=Bq@fit(Bs*(A==arm)[:,None],Bs,0.5)
                term=np.sum(pw*pa*(ah-1/pa)*(Qt-Qbar)); b+= term if arm==1 else -term
                if arm==1: err.append(np.sqrt(np.sum(pw*pa*(ah-1/pa)**2)/np.sum(pw/pa)))
            out.append(b)
        print(f"NA fit n={n} J={J}: D-Qwrong bias/SD={np.mean(out)/np.sqrt(V/n):+.3f} rel err alpha1={np.mean(err):.3f}")
