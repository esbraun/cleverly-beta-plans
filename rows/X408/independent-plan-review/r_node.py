"""Does the total's standard error of a static hazard fit come from main's node supplement?"""
from routes import *
def show(tag,r,lab,ctl="ctl"):
    with proto.setting("off"): e=total(r,lab)
    print(tag,"total: se %.2e, curve-only se %.2e, supplement %.2e, %s"%(e.plugin_std_error,(np.mean(e.influence_curve**2)/len(e.influence_curve))**.5,0 if e.node is None else e.node.node_variance,e.inference))
    for c in "PQ":
        x=r.estimates[f"cif_regimen[{lab}, {c} @ t=2]"]; print("   ",c,"%.4f se %.2e node %s %s"%(x.psi,x.plugin_std_error,x.node is not None,x.inference))
show("static hazard",seeded(ds,"hazard",regimens=one),"rule")
show("static iterated",seeded(ds,"iterated_mean",regimens=one),"rule")
show("dynamic hazard",seeded(d,"hazard"),"rule")
z=ds.copy(); show("static hazard, weights",seeded(z.assign(wt=np.random.default_rng(1).uniform(.5,2,len(z))),"hazard",regimens=one,weights="wt"),"rule")
