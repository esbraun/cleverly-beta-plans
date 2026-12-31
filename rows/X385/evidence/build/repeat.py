"""Reproduce the pre-repair JK1 rounding difference, leaving code untouched."""
from pathlib import Path
from unittest.mock import patch
from contextlib import nullcontext
src=(Path(__file__).parent/'compare.py').read_text()
exec(src[:src.index("for eng in [")])
from cleverly.longitudinal.estimator import _SequentialEstimator
original=_SequentialEstimator._replicate_refit
def reduced(self,data,estimates,draw,classification,fits=None,columns=None):
    return original(self,data,estimates,draw,classification,fits)
guard=patch.object(_SequentialEstimator,"_replicate_refit",reduced) if root.name=="tmle" else nullcontext()
with guard,pytest.MonkeyPatch.context() as mp:
    for j in range(12):
        route=str(j)
        ns["test_design_refits"](False,mp)
        print(j,out[f"{j}#1|ey_regimen[never]"][:4],flush=True)
