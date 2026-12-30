import sys
sys.path.append("plans/rows/X334/evidence")
from flag_probe import cells
for k,(draw,fit) in cells().items():
    if "boundaries" in k and "p4" in k and "option" in k:
        d,t=draw(1700)
        r=fit(d)
        for name in t:
            e=r[name]
            if e.components: print(k,name,e.support,e.interval_scale,e.supplies_inference)
