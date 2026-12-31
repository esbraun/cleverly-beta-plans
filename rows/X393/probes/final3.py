"""Tighten the prototype to the carrying horizon. Check formatted evidence."""
from replay3 import *
from trial3 import install
from check3 import mark
import trial3
from cleverly.estimators.serialize import dumps,loads
import time

def witness(x):
    for d in x.repeats:
        b=d.replay_recipe.node_bounds
        if not b: continue
        for f in d.fits.values():
            h=f.hazard
            if h is None:
                for s in f.steps:
                    if s.time in b.get(f.cause,{}) and s.fluctuation is not None and not s.fluctuation.converged:
                        u=b[f.cause][s.time]
                        return (f.regimen.label,f.cause,f.horizon,s.time,float(u.time),u.reported)
            elif not h.converged:
                for c,nodes in b.items():
                    for t,u in nodes.items():
                        if t<=f.horizon:
                            return ("hazard",tuple(dict.fromkeys(v[0] for v in h.targets)),c,t,float(u.time),u.reported)
if __name__=="__main__":
    t=time.process_time()
    trial3.mark=witness
    install()
    for seed,h,kw in [(90000,False,{}),(412,True,{}),(412,True,dict(regimens={"zero":[0],"one":[1]})),
        (412,True,dict(horizons=[1,2],node_bounds={2:(.001,1.)},max_iter=1)),
        (412,True,dict(horizons=[1],node_bounds={2:(.001,1.)},max_iter=1))]:
        x,rs,w=run(*case(seed,h,**kw))
        print(seed,kw,sum(bool(mark(z)) for z in rs),sum(bool(witness(z)) for z in rs),
              [z.message for z in x.fit_warnings if "Bounded variance" in z.message])
        assert x.fit_warnings==loads(dumps(x)).fit_warnings
    print("CPU seconds",time.process_time()-t)
