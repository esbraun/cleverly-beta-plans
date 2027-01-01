from check import t,np
import inspect
g=t["build"].__globals__
for rule in ["sample_size","scaled_var"]:
    exec(inspect.getsource(t["build"]).replace("cross_fit=False",f"cross_fit=False,stopping='{rule}'"),g)
    for r in t["pair"]("drtmle","Z")[:2]:
        print(rule,r.estimates["ate"].psi,r.fluctuations["mean"].thresholds)
