import sys
sys.path.insert(0, "/tmp/claude-0/fix9-ir/wt")
import numpy as np
import cleverly.learners.density as dm
import tests.unit.test_dose_response_design as t
fn = getattr(t.population, "__wrapped__", None) or t.population.__pytest_wrapped__.obj
a_edges = None
orig = t.bin_edges
def core(values, k, name=None):
    return dm._equal_mass_edges(np.asarray(values, float), k, name)
for label, f in (("refined (as committed)", orig), ("equal-mass core (pre-fix grid)", core)):
    t.bin_edges = f
    print(label, fn(), flush=True)
