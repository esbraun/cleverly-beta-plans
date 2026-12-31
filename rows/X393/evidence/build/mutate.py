"""Run from tmle. Replace only in memory, restoring after each pytest run."""
import contextlib
import inspect
import io
import sys
import textwrap
from pathlib import Path
from unittest.mock import patch

import pytest
from cleverly.longitudinal import estimator as m

path = "tests/unit/test_longitudinal_bound_refit_warning.py"
W = "_bound_refit_witness"
mutations = [
    ("none", W, None, None, ""),
    ("scaled", W, "bound.reported", "(bound.lower, bound.upper)", "test_mean"),
    ("cap", W, "not solve.converged", "solve.failure == 'bound_excludes_data'", "test_cap"),
    ("exclusion", W, "not hazard.converged", "hazard.bound_excludes_data", "test_hazard"),
    ("one_arm", W, "labels!r", "labels[:1]!r", "test_hazard"),
    ("first_bound", W, "join(applicable)", "join(applicable[:1])", "test_hazard_records"),
    ("first_node", W, "not hazard.converged", "not (hazard.nodes or (hazard,))[0].converged", "test_hazard_records"),
    ("all_horizons", W, "time <= fit.horizon", "True", "test_hazard_records"),
    ("first_horizon", W, "draw.fits.values()", "list(draw.fits.values())[:1]", "test_pooled"),
    ("reason", W, "not solve.converged", "solve.failure is not None", "test_held_policy"),
    ("full_gate", "_jackknife", "if matches:", "if matches and len(matches) < len(tasks):", "test_cluster_edges"),
    ("zero_scale", "_replicate_refit", "rw.rscales[r] > 0", "True", "test_replicates"),
    ("failed_gate", "_replicate_refit", "if matches:", "if matches and not failed:", "test_lost_follower"),
    ("last", "_bound_refit_message", "matches[0]", "matches[-1]", "test_order"),
    ("unrecorded", "_jackknife", "_bound_refit_message(matches), DataWarning,", "_bound_refit_message(matches), DataWarning, record=False,", "test_filters_and_saved or test_refutation"),
]
for label, name, old, new, selector in mutations:
    owner = m if hasattr(m,name) else m._SequentialEstimator
    original = getattr(owner,name)
    if old is None:
        def mutant(result):
            return None
    else:
        source = textwrap.dedent(inspect.getsource(original))
        assert old in source, label
        ns = {}
        exec("from __future__ import annotations\n"+source.replace(old,new),vars(m),ns)
        mutant = ns[name]
    args = [path,"-q","-p","no:cacheprovider","--disable-warnings","--tb=line",
            "--basetemp=../tmp/"+sys.argv[1]+"-"+label]
    if selector:
        args.extend(["-k",selector])
    output = io.StringIO()
    with patch.object(owner,name,mutant), contextlib.redirect_stdout(output):
        code = pytest.main(args)
    assert getattr(owner,name) is original
    lines = output.getvalue().splitlines()
    print(label,"restored",code,lines[-1],flush=True)
    for line in lines:
        if line.startswith("FAILED ") or "Error:" in line:
            print(line[:230])
    assert code == 1, (label,lines[-10:])

