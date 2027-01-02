"""Conditional on an assignment of positive probability. No draws."""
from itertools import product
from fractions import Fraction as F
from time import process_time
import numpy as np
from cleverly.inference import _hidden as h
from cleverly.inference.delta import reference_quantile

start = process_time()
X = ["11","10","01","00","10"]
Z = ["00","00","10","10","10"]


def check(e, l, t):
    # One shared follower, then D, T, U and C. The extra T rows follow Z.
    rows = ([(0,1,1,0)] + [(1,1,0,0)]*(e-1) + [(1,0,0,0),(1,0,0,1)]
            + [(2,0,1,0)]*(l-1) + [(2,1,0,0)]*(t-1) + [(2,1,0,1)]
            + [(3,0,0,0),(3,0,0,1),(4,1,0,1)])
    s,a,b,y = np.array(rows).T
    n = len(s)
    g = np.full((n,2), .5)
    def node(x):
        return h.Node(x,g,g,s>=0)
    pop = h.Population(np.arange(n),np.ones(n),y.astype(float),(2,None),(node(a),node(b)))
    def record(paths):
        u,v = np.array([list(p) for p in paths],int)[s].T
        p = np.full_like(g,.1)
        return h.PolicyRecord(pop,(np.eye(2)[u],np.eye(2)[v]),(p,p),
                              (np.zeros(n),y-.1),final_score=4.*((a==u)&(b==v)))
    x,z = record(X),record(Z)
    E,L = (s<=1), np.isin(s,[0,2])
    assert (E & (x.final_score>0)).sum()==e
    assert (L & (x.final_score>0)).sum()==l
    q = lambda m: 1-.025**(1/m)
    union = np.maximum(E*q(e),L*q(l)).sum()
    k = n*reference_quantile(.05)
    f = 4*l*q(l)
    early = ((4*e*q(e))**2-e*(.4*k/n)**2)**.5
    for first,second,counts in [(x,z,(1,0)),(z,x,(0,1))]:
        base = k*h.hidden_variance(first,second,.05,level_counts=counts)**.5
        assert abs(base-f-early)<1e-10, (e,l,t,base,f,early)
        paid = min(base,max(f,early,union))
        assert (paid<union)==(base<union) and f<=paid<=base
    m = e+l-1
    mass = int((E|L).sum())
    oracle = mass*q(m)
    assert oracle <= union+1e-10
    r = F(11,20)
    reject = (1-r)**m > F(1,40) and r*mass > base
    if (e,l,t)==(2,3,24):
        print(n,m,mass,f,early,base,union,oracle,float(r*mass),float((1-r)**m))
        assert reject
    if (e,l,t)==(2,3,24):
        import pandas as pd
        from cleverly.longitudinal import LTMLE, DynamicRegimen
        from sklearn.dummy import DummyClassifier, DummyRegressor
        def plan(name, paths):
            tab = np.array([list(p) for p in paths],int)
            return DynamicRegimen(name, (
                lambda h: tab[h["S"].astype(int),0],
                lambda h: tab[h["S"].astype(int),1]), rule_kind="known")
        for ref in ("z","x"):
            fit = LTMLE({"x":plan("x",X),"z":plan("z",Z)},reference=ref,
                        n_folds=1,random_state=430801733,simultaneous=False,
                        outcome_learner=DummyClassifier(),pseudo_learner=DummyRegressor()
                        ).fit(pd.DataFrame(dict(S=s,A=a,B=b,Y=y)),treatment=["A","B"],
                              baseline=["S"],outcome="Y",treatment_probabilities=g)
            est, = [v for name,v in fit.estimates.items() if name.startswith("ate_")]
            print(ref,est._restored,est.psi,est.ci,k*est._added**.5)
            left,right = (fit.estimates[f"ey_regimen[{name}]"]._record for name in ("x","z"))
            print("actual",k*h.hidden_variance(left,right,.05,level_counts=(1,0))**.5)
    return int(base<union), int(base<oracle), int(reject)


laws = [check(e,l,t) for e,l,t in product(range(2,5),range(2,5),[2,8,24])
        if e+2 != l+t]
print(len(laws), np.sum(laws,axis=0), "CPU seconds", process_time()-start)
