from check import check,t,np
from cleverly.riesz import dictionary as dic, min_distance as md, targeting as rt
from cleverly.estimators import targeting as dr
from cleverly.exceptions import CleverlyError

w=np.array([-0.,np.nextafter(0.,1.),1.])
print("positive",w>0)
for k in [240,300]:
    print("stop",k,dr._negligible_bar(k),dr._solved(.5,4e-6,1e-6,dr._negligible_bar(k)))
for n in [3124,3125]:
    j=dic.terms_per_column(n)
    p=dic.default_columns(2,1,j)
    print(n,j,p,md.penalty_level(n,p,.75,.1))
for n in [4,5]:
    try:
        print(md.inner_assignment(np.arange(n),5,np.random.default_rng(938174622)))
    except CleverlyError as e:
        print(str(e)[:144])
for rows in [w>=0,w>0]:
    try:
        rt.check_direction(np.array([[1.],[0.],[0.]]),np.ones(3),w,rows,
            members=["a"],stage=rt.StageName(0,1),kind="linear",floor=None)
        print("pass")
    except CleverlyError as e:
        print(str(e)[:144])
g=t["build"].__globals__
import inspect
exec(inspect.getsource(t["build"]).replace("cross_fit=False","cross_fit=True"),g)
t["build"]=g["build"]
a,b,ix=t["pair"]("drtmle","Z")
print("gap",(b.estimates["ate"].psi-a.estimates["ate"].psi)/a.estimates["ate"].std_error)
for r in a,b:
    f=r.fluctuations["mean"].reduction
    print("rounds",f.rounds,f.exit_reason,np.array(f.trace)[9:15])
for path in ["outcome.observed","propensity.values","reduced.qr","reduced.gr1","reduced.gr2"]:
    from operator import attrgetter
    x,y=(np.asarray(attrgetter(path)(r.nuisance)) for r in (a,b))
    print(path,np.max(abs(x-y[ix])))
