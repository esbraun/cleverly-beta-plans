"""Main against head on registered draws, my own reader: psi, both SEs, limits, label, status, exit."""
import sys,json,time
import cleverly, numpy as np
from tests.studies import projection_methods as pm, projection_methods_properties as prop, few_cluster_point_estimands as fc
part=int(sys.argv[1]); print(cleverly.__file__,file=sys.stderr)
jobs=[(g.label,i) for g in pm.GROUPS if g.method=="drtmle" and g.n<=4000 for i in range(200,206)]
G={g.label:g for g in pm.GROUPS}
keys=[k for k in fc.grid() if k[0]=="drtmle_known"]
jobs+=[(k,i) for k in keys[::3] for i in (300,301,302)]
for key,i in jobs[part::2]:
    if isinstance(key,str):
        g=G[key]; f,_=pm.draw_from_seed(key,g.n,prop.sample_seed(key,i)); r=pm.fit(g,f,prop.fold_seed(key,i))
    else:
        fit,opt,name,j=key; f=fc.draw(name,j,opt,fc.draw_seed(name,opt,j,i,"property")); f,_=fc.positivity_frame((name,opt,j),i,"property",f); r=fc.fit_result(fit,opt,name,f,j*fc.OPTIONS[opt].clusters)
    ex=[(str(k),bool(x.converged),str(getattr(getattr(x,"reduction",None),"exit_reason",None))) for k,x in r.fluctuations.items()]
    for n,e in r.estimates.items():
        s=bool(e.supplies_inference)
        print(json.dumps([str(key),i,n,s,str(e.support.label),str(e.inference),ex,[float(e.psi),float(e.plugin_std_error)]+([float(e.std_error),*map(float,e.ci)] if s else [])]),flush=True)
