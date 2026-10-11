import sys
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
import numpy as np
from cleverly.longitudinal import sequential
import tests.unit.test_event_free_node as t

def general(target, fitted_on):
    v = np.unique(np.asarray(target, float)[np.asarray(fitted_on, bool)])
    return float(v[0]) if v.size == 1 else None

class MP:
    def setattr(self, obj, name, value): setattr(obj, name, value)

real = sequential.constant_target
sequential.constant_target = general
try:
    import pytest
    with pytest.MonkeyPatch.context() as mp:
        t.test_a_constant_inside_the_unit_interval_is_not_read(mp)
    print("MUTANT SURVIVED (witness blind)")
except AssertionError as e:
    print("mutant killed", str(e)[:120])
