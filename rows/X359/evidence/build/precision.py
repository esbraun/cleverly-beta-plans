"""Solve on the exact rational span of two cubic regressions divided by g and 1-g."""
from decimal import Decimal as D, getcontext
from pathlib import Path
exec(Path(__file__).with_name("stages.py").read_text().split("with _first_order_curves(), warnings")[0])
with _first_order_curves(), warnings.catch_warnings():
    warnings.simplefilter("ignore")
    sys.setprofile(capture)
    check("strata",0,"estimated")
getcontext().prec=48
r=reference.copy()
g=list(map(D.from_float,r["g"]))
lo=D.from_float(r["lo"])
assert min(g)>lo and max(g)<1-lo
X=[[D(1),p,p*p,1/p,1/(1-p)] for p in g]
beta=[D(0)]*5
for step in range(30):
    P=[max(lo,min(1-lo,1/(1+(1-p)/p*(-sum(a*b for a,b in zip(x,beta))).exp()))) for x,p in zip(X,g)]
    R=[int(a)-p for a,p in zip(r["A"],P)]
    W=[p*(1-p) if lo<p<1-lo else D(0) for p in P]
    cols=list(zip(*X))
    M=[[sum(a*b*w for a,b,w in zip(x,y,W)) for y in cols]+[sum(a*b for a,b in zip(x,R))] for x in cols]
    error=max(abs(row[-1]) for row in M)/len(g)
    if error<D('1e-35'):
        break
    for i in range(5):
        M[i]=[v/M[i][i] for v in M[i]]
        for j in range(5):
            if i!=j:
                M[j]=[a-M[j][i]*b for a,b in zip(M[j],M[i])]
    beta=[b+row[-1] for b,row in zip(beta,M)]
assert error<D("1e-35")
print("iterations, score",step,error)
exact=np.array(P,float)
lib=library["current"].bounded_propensity(library["bounds"])[:,1]
for name,a in [("library",lib),("ref9",r["gs"])]:
    print(name,"max probability gap",max(abs(exact-a)))
from dataclasses import replace
ref9.solve_bounded_mechanism=lambda *a,**kw: replace(r["sol"],propensity=exact)
args=tuple(r[k] for k in ("A","y","span","phi","q","g","T","k"))
_,curve=base_estimated(args,{})
for name,a in [("library",np.column_stack([e.influence_curve for e in library["result"].estimates.values()])),("ref9",r["D"]@r["Mi"]@r["T"].T*r["span"])]:
    print(name,"max curve gap in SE",np.max(abs(a-curve)/curve.std(0,ddof=1)*np.sqrt(len(g))))

from cleverly.fluctuation.mechanism import solve_bounded_mechanism
from cleverly.fluctuation._span import span_basis
from cleverly.fluctuation.reduced import reduced_mechanism_covariate
z=(r["g"]-np.mean(r["g"]))/np.std(r["g"])
analytic=np.linalg.qr(np.vander(z,5)/(r["g"]*(1-r["g"]))[:,None])[0]
H=reduced_mechanism_covariate(library["reduced"],library["raw"],bounds=library["bounds"])
for name,h in [("library",H),("ref9",r["H"])]:
    projected=analytic@(analytic.T@h)
    for label,x in [("actual",h),("projected",projected)]:
        u,_=span_basis(x,np.ones(len(g)))
        fit=solve_bounded_mechanism(r["A"],r["g"],u,np.ones(len(g)),bounds=library["bounds"])
        print(name,label,"span residual",np.linalg.norm(u-analytic@(analytic.T@u)),"max probability gap",max(abs(fit.propensity-exact)))
