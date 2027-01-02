"""Run from the repaired library tree with BASE on the import path."""
import runpy
import warnings
import pytest
warnings.simplefilter("ignore")
cells=runpy.run_path("tests/unit/test_required_cells.py")
pos=runpy.run_path("tests/unit/test_positive_observations.py")
for panel in (False,True):
    for ratio in ("classifier","density"):
        with pytest.MonkeyPatch.context() as mp:
            try: cells["test_before_learning"](mp,panel,ratio,0)
            except pytest.fail.Exception as exc: print("panel",panel,ratio,"failed",exc)
            else: raise AssertionError("unexpected pass")
for name,args in [('test_cluster',(True,)),('test_zero_tilt_count',())]:
    try: pos[name](*args)
    except AssertionError: print(name,"failed on BASE")
    else: raise AssertionError("unexpected pass")
