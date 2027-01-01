import inspect
import battery as b
from norm import ip,norm,raw
for m in (raw,norm):
    ip.solve_bounded_mechanism=m
    if m is raw:
      for fn,old,new in [(b.pair,"4 * d.Y","1e-4 * d.Y"),(b.compare,"y /= 4","y /= 1e-4")]:
        exec(inspect.getsource(fn).replace(old,new),vars(b))
    for r in b.ROUTES:
        if "Y" not in r.cells: continue
        try:
            a,z,i=b.pair(r.name,"scale")
            checks=b.compare(r.name,"scale",a,z,i)
            b.finish(r.name,"scale",checks)
            print(m.__name__,r.name,max(max(abs(x.delta)) for x in checks))
        except Exception as e:
            if m is norm or r.name!="iptw": raise
            print(m.__name__,r.name,type(e).__name__)
