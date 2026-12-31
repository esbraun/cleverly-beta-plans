"""Check hazard attribution, later-only bounds, and post-fit functions."""
from replay3 import *
from check3 import mark
from trial3 import install
import time
def detail(x):
    for draw in x.repeats:
        b=draw.replay_recipe.node_bounds
        if not b: continue
        for f in draw.fits.values():
            h=f.hazard
            if h is None or h.converged: continue
            for c,nodes in b.items():
                for t,node in nodes.items():
                    if t<=f.horizon:
                        return (tuple(dict.fromkeys(v[0] for v in h.targets)),h.targets,
                                h.failure,float(node.time),node.reported)
start=time.process_time()
for alg in ("iterative","one_step"):
    for reg in ({"one":[1]},{"zero":[0],"one":[1]}):
        x,rs,_=run(*case(412,True,targeting=alg,regimens=reg))
        print(alg,len(reg),[(i,detail(z)) for i,z in enumerate(rs) if mark(z)])
for variant in (False,True):
    if variant: install()
    x,_,_=run(*case(90000))
    names=list(x.estimates)[:2]
    for e in (x.contrast(lambda z:z[1]-z[0],names),x.ratio(*names)):
        print(variant,e.psi,e.std_error,e.ci,e.inference,e.support.label)
print("CPU seconds",time.process_time()-start)
