"""Google only. Recheck the plan's missing_2k probe on its unregistered keys."""
import sys
from tests.studies import _design_width_law as dw

shard=int(sys.argv[1])
assert 1<=shard<=3
design=dw.DESIGNS["missing_2k"]
for i in range(shard-1,150,3):
    frame=dw.draw(design,[426870119,97,i,12,3])
    fit=dw.fit(design,frame)
    e=fit["ate"]
    assert e._mar is not None
    print(i,e._pre_mar_std_error(),e.plugin_std_error,flush=True)
