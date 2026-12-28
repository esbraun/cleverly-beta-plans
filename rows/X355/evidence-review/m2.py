"""M2: the interval recomputed from the bootstrap draws; the same route under a status main has."""
from common import *
f=table({(0,0):500,(1,0):250,(1,1):250},seed=5)
r=two_visits(f,.1,treatment_learner=DummyClassifier(),n_bootstrap=20)
def show(r,k):
    for x in (r[k].bootstrap,r.bootstrap.interval(k)): print("  ",r[k].inference,x.diagnostic,x.withheld,x.ci)
show(r,"ey_regimen[q]")
f=table({(0,0):500,(1,0):250,(1,1):250},seed=5); f.loc[f.index[f.A1==0][:40],"A2"]=1
r=quiet(lambda:LTMLE({"always":1},g_bounds=(.6,1.),n_bootstrap=20,**settings(**(ITERATED|{"treatment_learner":DummyClassifier()}))).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"]))
k=list(r.estimates)[0]; print("truncation status, no policy"); show(r,k)
