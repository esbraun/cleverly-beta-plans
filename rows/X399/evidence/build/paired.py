"""Use the BASE import path and the X399 probes directory."""
from pathlib import Path
import numpy as np
import replay
source=Path("tmle/tests/studies/x399.py").read_text()
prefix=source[:source.index("    mask = (w > 0)")]
prefix=prefix.replace("        def alt(bound):",'''        assert x._contrast is not None
        revised = replay.revised(e, arm, natural, b, o)
        np.testing.assert_allclose([s,v,r3],[x._contrast.bound,x._contrast.exact,revised._contrast.bound],atol=1e-10,rtol=1e-9)
        def alt(bound):''')
exec(prefix+'''
    for x in tab.itertuples():
        l,h,control,hide=old[x.estimand]
        assert hide==(x.interval_status=="few_responders")
        assert l.psi==x.psi
        if not hide: np.testing.assert_allclose(l.ci,[x.ci_lower,x.ci_upper],atol=1e-10,rtol=1e-9)
    return sum(int(y[-1]) for y in old.values())
''')
for j,name in enumerate(cells):
    print(name, sum(draw(j,i,True) for i in range(10)), "hidden of 20", flush=True)
