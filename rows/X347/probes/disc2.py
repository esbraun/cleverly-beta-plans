import sys
sys.argv=["x","hz","6","1"]
exec(open("disc.py").read())
print(d.groupby(["W","A"]).Y1.agg(["sum","size"]))
E1=[r.estimates[k] for k in r.estimates]
for e in E1:
    print(e.psi,e.std_error,getattr(e,"influence_std_error",None),np.std(e.influence_curve)/n**.5, e.node is not None)
q=d.copy(); q["ic"]=E1[2].influence_curve; q["i0"]=E1[0].influence_curve; q["i1"]=E1[1].influence_curve
print(q.groupby(["W","A","Y1"])[["ic","i0","i1"]].agg(["mean","std"]).round(5).to_string())
for f in r.fits.values(): print(f.hazard.converged,f.hazard.outcome_floor.lower,f.hazard_constant_nodes)
e=E1[2]
print({k:(v if not hasattr(v,"shape") else v.shape) for k,v in vars(e).items() if k not in("influence_curve",)})
print(e.ci,e.pvalue, type(e).ci)
