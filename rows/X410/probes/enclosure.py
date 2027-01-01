"""Test an order enclosure and the compatibility of the three requirements."""
from fractions import Fraction as F
import warnings
import numpy as np
import pandas as pd
from cleverly.interventions import Stochastic
from cleverly.longitudinal import DynamicRegimen, LTMLE
from tests.discrete_law_longitudinal import CellMeans
import cleverly.inference.node_variance as nv

N, K = 256, 20_000_000
eps = 2.**-52
i = np.arange(N)
treated = i % 4 == 0
u = F(1, 2**53)
b = (N+8)*u/(1-(N+8)*u)
r = F(5,2)
half = F(1,200_000_000)
base = nv.cell_reach

def pair(k):
    return (1.5, 1.5 + k*eps)

def factor(k):
    return .75 + (1+(1-k)%4)*eps/2

def ambiguous(ab):
    # Exact arithmetic for the two groups. Only two adjacent edges matter.
    a,z = map(F,ab)
    mean = (a+3*z)/4
    return r*a/mean*(1-b) <= r-half or r*z/mean*(1+b) >= r+half

def policy(history):
    return np.tile([.375,.625],(len(history),1))

def fit(ab, local=False, shuffle=False):
    def reach(units,order,mass,coefficient,*,alpha,n):
        old = base(units,order,mass,coefficient,alpha=alpha,n=n)
        assert len(np.unique(order)) <= 2
        if local and ambiguous(ab):
            return max(old, float(sum(map(F,mass[coefficient==0]))/n))
        return old

    d = pd.DataFrame(dict(W=(i//4)%2,A=treated.astype(float),
                          Y=(~treated & (i%5==0)).astype(float),
                          wt=np.where(treated,*ab)))
    if shuffle:
        d = d.sample(frac=1,random_state=10410817).reset_index(drop=True)
    plan = DynamicRegimen("a",(Stochastic(policy,"draw",density_kind="known"),))
    nv.cell_reach = reach
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            e = LTMLE({"a":plan,"b":0},reference="b",horizons=[1],n_folds=1,
                      random_state=10410819,simultaneous=False,survival_model="hazard",
                      outcome_learner=CellMeans()).fit(
                d,outcome=["Y"],treatment=["A"],baseline=["W"],weights="wt",
                mechanism_law="target", treatment_probabilities=np.full((N,1),.25))["risk_regimen[a @ t=1]"]
        return e
    finally:
        nv.cell_reach = base

def check():
    for j in range(0,K,250_000):
        k = np.arange(j,j+250_000,dtype=np.int64)
        s = factor(k)
        assert np.array_equal((1.5+k*eps)*s,(1.5+(k+1)*eps)*s)
    print("collisions",K,"radius",float(r*b))
    lo,hi = 0,K
    while hi > lo+1:
        mid = (lo+hi)//2
        if ambiguous(pair(mid)):
            hi = mid
        else:
            lo = mid
    s = factor(lo)
    same = tuple(x*s for x in pair(lo))
    assert same == tuple(x*s for x in pair(hi))
    print("boundary",lo,hi,repr(s),same)
    for name,ab in (("tie",pair(0)),("before",pair(lo)),("after",pair(hi)),
                    ("scaled",same),("split",pair(K))):
        a = fit(ab)
        c = fit(ab,True)
        perm = fit(ab,True,True)
        print(name,ambiguous(ab),*(round(v,10) for v in
              (a.psi,a.std_error,c.std_error,perm.std_error,*a.ci)))
        if name=="tie":
            assert a.std_error == c.std_error
    assert fit(pair(K)).std_error > 5*fit(pair(0)).std_error

if __name__ == "__main__":
    check()
