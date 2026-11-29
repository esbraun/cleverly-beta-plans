# Tensor cosine sieve: limit D-Qwrong ATE bias of the exact projection on NA (main-terms Q limit),
# and projection errors of the DL-mtp ratios (P-smooth, P-cap) onto the (A, W1) x W3 cosine tensor.
import numpy as np
from scipy.optimize import minimize
src=open('cosine.py').read().split("for law in")[0]; exec(src)
lg,lq=LAWS["NA"]; g1=ex(lg()); Q=lambda A: ex(lq(A)); Q1,Q0=Q(1),Q(0); ate=np.sum(pw*(Q1-Q0))
V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
X=lambda A: np.column_stack([np.ones_like(W1),np.full_like(W1,A),W1,W2,W3])
def nll(beta):
    s=0
    for A,pa in ((1,g1),(0,1-g1)):
        p=ex(X(A)@beta);y=Q(A); s-=np.sum(pw*pa*(y*np.log(p)+(1-y)*np.log(1-p)))
    return s
beta=minimize(nll,np.zeros(5),method='BFGS').x
for J in (4,5):
    T=np.einsum('ni,nj->nij',cosb(u1,J),cosb(u2,J)).reshape(len(u1),-1); q=np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]]); b=0
    for A,pa in ((1,g1),(0,1-g1)):
        ab=proj(q,1/pa,pw*pa); t=np.sum(pw*pa*(ab-1/pa)*(Q(A)-ex(X(A)@beta))); b+= t if A==1 else -t
    print("NA cosine J",J,"limit D-Qwrong ATE bias/SD@4000",round(b/np.sqrt(V/4000),4))
from numpy.polynomial.legendre import leggauss
x,wq=leggauss(96); a,bb=np.meshgrid(x,x,indexing='ij')
W1m=np.tile(a.ravel(),2); A=np.tile((bb.ravel()+1)/2,2); W3m=np.repeat([0.,1.],a.size); pwm=np.tile(np.outer(wq,wq).ravel()/4,2)*0.5
th=1.2*np.tanh(0.9*W1m+0.6*W3m-0.3); g=lambda v: 1+th*(v-0.5); w=pwm*g(A)
hs=g(1.5-np.sqrt(2.25-2*A))/np.sqrt(2.25-2*A)/g(A); hc=np.where(A>=0.2,g(A-0.2),0)/g(A)+(A>0.8)
for name,h in (("P-smooth",hs),("P-cap",hc)):
    for J in (4,5,8):
        T=np.einsum('ni,nj->nij',cosb(A,J),cosb((W1m+1)/2,J)).reshape(len(A),-1); q=np.column_stack([T*(W3m==0)[:,None],T*(W3m==1)[:,None]])
        hb=proj(q,h,w); print(name,"cosine J",J,"rel err",round(np.sqrt(np.sum(w*(hb-h)**2)/np.sum(w*h**2)),4))
