"""Quadrature at the registered few-cluster laws, population main-effects limit and targeting."""
import numpy as np
from scipy.special import roots_hermitenorm,expit
from scipy.optimize import root
from scipy.linalg import eigvalsh
from tests.studies import few_cluster_point_laws as laws
from tests.studies.few_cluster_point_estimands import BINARY_LAWS
def check(name,n):
    law=laws.LAWS[name]
    pop=laws.population(law)
    x,w=roots_hermitenorm(n)
    w=w/w.sum()
    dim=len(law.covariates)
    X=np.stack(np.meshgrid(*([x]*dim)),axis=-1).reshape(-1,dim)
    wt=np.prod(np.stack(np.meshgrid(*([w]*dim)),axis=-1),axis=-1).ravel()
    g=laws.propensities(law,np.column_stack([X,np.zeros((len(X),3-dim))]))
    def mean(arm):
        answer=0.
        for size,p in zip(pop.sizes,pop.weights):
            a,*b=laws.outcome_index(law,arm,size)
            answer+=p*laws.logistic_normal(a+X@b[:dim],abs(b[-1]),nodes=200)
        return answer
    y=np.stack([mean(0),mean(1)],axis=1)
    phi=np.c_[np.ones(len(X)),X[:,0]]
    def solve(fn,d):
        z=root(fn,np.zeros(d),tol=1e-11)
        assert abs(fn(z.x)).max()<1e-9
        return z.x
    D=np.vstack([np.c_[np.ones(len(X)),X,np.full(len(X),a)] for a in (0,1)])
    mass=(wt[:,None]*g).T.ravel()
    q=D@solve(lambda b:D.T@(mass*(expit(D@b)-y.T.ravel())),D.shape[1])
    beta=solve(lambda b:phi.T@(wt*(expit(phi@b)*y.sum(1)-y[:,1])),2)
    e=expit(phi@beta)
    H=np.vstack([phi*((e-a)/g[:,a])[:,None] for a in (0,1)])
    z=expit(q+H@solve(lambda h:H.T@(mass*(expit(q+H@h)-y.T.ravel())),2)).reshape(2,-1).T
    def jac(Q):return phi.T@((wt*e*(1-e)*Q.sum(1))[:,None]*phi)
    J=jac(y)
    B=jac(z)
    A=jac(z+g*(y-z)/g)
    print(name,n,"beta",beta,"relative",eigvalsh(B,J),"error",abs(A-J).max())
for n in (10,16):
    for name in BINARY_LAWS:check(name,n)
