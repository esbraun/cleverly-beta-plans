# Prototype cost of one direct point-mean representer fit with the rev-1 additive sieve and the
# fixed main-terms dictionary (same CNS tuning and inner CV as cost2.py), and of one FLEX
# outcome fit (tensor cubic B-splines crossed with A and W3, ridge logistic, 10 folds).
import numpy as np, time
exec(open('cost2.py').read().split("rng=np.random.default_rng(1)")[0])
def additive(W,ref,k):
    u1=ecdf(ref[:,0],W[:,0]);u2=ecdf(ref[:,1],W[:,1]); w3=W[:,2]
    return np.column_stack([np.ones(len(W)),u1,u2,w3,bs(u1,k)[:,1:],bs(u2,k)[:,1:],u1*u2,u1*w3,u2*w3])
def main(W,ref,k):
    u1=ecdf(ref[:,0],W[:,0]);u2=ecdf(ref[:,1],W[:,1]); return np.column_stack([np.ones(len(W)),u1,u2,W[:,2]])
def ridge_logit(B,y,lam=1e-3):
    beta=np.zeros(B.shape[1])
    for _ in range(25):
        p=1/(1+np.exp(-B@beta)); H=(B*(p*(1-p))[:,None]).T@B+lam*len(y)*np.eye(B.shape[1])
        step=np.linalg.solve(H,B.T@(y-p)-lam*len(y)*beta); beta+=step
        if np.max(np.abs(step))<1e-8: break
    return beta
rng=np.random.default_rng(1)
for n in (1000,4000):
    W=np.column_stack([rng.uniform(-1,1,n),rng.uniform(-1,1,n),rng.binomial(1,.5,n)])
    g=1/(1+np.exp(-(0.2+0.5*W[:,0]-0.4*W[:,1]+1.6*W[:,0]*W[:,1]*(2*W[:,2]-1)))); A=rng.binomial(1,g)
    Y=rng.binomial(1,0.5,n).astype(float)
    folds=rng.permutation(n)%10; k=max(1,int((0.9*n)**0.2))
    for name,dic in (("additive",additive),("mainterms",main)):
        t0=time.time()
        for v in range(10):
            tr=np.where(folds!=v)[0]; ref=W[tr]; inner=rng.permutation(len(tr))%5
            for c1 in (1.25,1,0.75,0.5):
                for u in range(5):
                    itr=tr[inner!=u]; Bs=dic(W[itr],ref,k); tune(Bs*(A[itr]==1)[:,None],Bs,c1)
            Bs=dic(W[tr],ref,k); tune(Bs*(A[tr]==1)[:,None],Bs,1.0)
        print(n,name,"p",Bs.shape[1],"seconds per arm",round(time.time()-t0,2))
    t0=time.time()
    for v in range(10):
        tr=np.where(folds!=v)[0]; ref=W[tr]; D=dictionary(W[tr],ref,k)
        B=np.column_stack([D,D*A[tr][:,None]]); ridge_logit(B,Y[tr])
    print(n,"FLEX p",B.shape[1],"seconds per fit",round(time.time()-t0,2))
