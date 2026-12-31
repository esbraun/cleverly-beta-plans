"""My own mutations of the build, applied in memory."""
import inspect,textwrap,sys,contextlib,io
from unittest.mock import patch
import pytest
from cleverly.longitudinal import estimator as m
E=m._SequentialEstimator
M=[("cause",m,"_bound_refit_witness","bounds.get(fit.cause, {})","next(iter(bounds.values()))"),
   ("any_node",m,"_bound_refit_witness","step.time in nodes and solve is not None and not solve.converged","solve is not None and not solve.converged and (nodes and (nodes.setdefault(step.time, next(iter(nodes.values()))) or True))"),
   ("index",m,"_bound_refit_witness","return node if grid is None else float(grid[node - 1])","return node"),
   ("no_cap",m,"_bound_refit_witness","applicable[:_WARNED_NAMES]","applicable"),
 ("bound_time",m,"_bound_refit_witness","horizon(fit.horizon)!r","float(bound.time)!r"),
 ("haz_index",m,"_bound_refit_witness","horizon(target[2]) for","target[2] for"),
 ("pair",m,"_bound_refit_witness","outcome bounds {bound.reported!r}","outcome bounds {(bound.lower,)!r}")]
for label,o,n,a,b in M:
    f=getattr(o,n); s=textwrap.dedent(inspect.getsource(f)); assert a in s,label
    ns={}; exec("from __future__ import annotations\n"+s.replace(a,b),vars(m),ns)
    buf=io.StringIO()
    with patch.object(o,n,ns[n]),contextlib.redirect_stdout(buf): pytest.main(["tests/unit/test_longitudinal_bound_refit_warning.py","-q","-k","cause_and_grid or many_hazard","-p","no:cacheprovider","--disable-warnings","--tb=no"])
    print(label,buf.getvalue().strip().splitlines()[-1],flush=True)
