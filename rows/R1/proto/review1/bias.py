import sys; FIX=len(sys.argv)>1
import numpy as np
from scipy.interpolate import BSpline
from numpy.polynomial.legendre import leggauss
from scipy.optimize import minimize
ex=lambda z:1/(1+np.exp(-z))
def bs(u,k):
    t=np.r_[[0]*4,np.linspace(0,1,k+2)[1:-1],[1]*4]; nb=len(t)-4
    return np.column_stack([BSpline(t,np.eye(nb)[i],3,extrapolate=False)(u) for i in range(nb)])[:,1:]
x,wq=leggauss(64); a,b=np.meshgrid(x,x,indexing='ij')
W1=np.tile(a.ravel(),2);W2=np.tile(b.ravel(),2);W3=np.repeat([0.,1.],a.size);pw=np.tile(np.outer(wq,wq).ravel()/4,2)*0.5
for law,extra,qextra in [("PL",0,0),("DL",1,1)]:
  g1=ex(0.3+0.9*W1-0.7*W2+0.8*W1*W2+0.3*W3+extra*0.6*np.sin(np.pi*W1))
  Q=lambda A: ex(-0.4+0.8*A+0.7*W1+0.9*W2**2-0.7*A*W2+0.4*W3+qextra*0.6*W1*W2)
  u1=(W1+1)/2;u2=(W2+1)/2;main=np.column_stack([u1,u2,W3])
  q=np.column_stack([np.ones_like(u1),main]) if FIX else np.column_stack([np.ones_like(u1),main,bs(u1,8),bs(u2,8),u1*u2,u1*W3,u2*W3])
  # main-terms logistic Q-bar limit: population MLE over (A,W)
  X=lambda A: np.column_stack([np.ones_like(W1),np.full_like(W1,A),W1,W2,W3])
  def nll(beta):
    s=0
    for A,pa in ((1,g1),(0,1-g1)):
      p=ex(X(A)@beta);y=Q(A); s-=np.sum(pw*pa*(y*np.log(p)+(1-y)*np.log(1-p)))
    return s
  beta=minimize(nll,np.zeros(5),method='BFGS').x
  bias=0;var=0;psi=[]
  for A,pa in ((1,g1),(0,1-g1)):
    w=pw*pa; c,*_=np.linalg.lstsq(q*np.sqrt(w)[:,None],(1/pa)*np.sqrt(w),rcond=None); abar=q@c
    Qb=ex(X(A)@beta); ba=np.sum(w*(abar-1/pa)*(Q(A)-Qb))   # theta_bar - theta_0 for arm
    bias+= ba if A==1 else -ba
  # efficient variance of ATE
  Q1,Q0=Q(1),Q(0);ate=np.sum(pw*(Q1-Q0))
  V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
  for n in (1000,2000,4000,16000): print(law,"Qwrong(main terms)+%s: ATE limit bias=%.5f  bias/SD at n=%d: %.3f"%("fixed main-terms dict" if FIX else "plan sieve",bias,n,bias/np.sqrt(V/n)))
