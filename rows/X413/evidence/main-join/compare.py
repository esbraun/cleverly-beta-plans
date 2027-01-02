"""Run once per tree from its root with src and the root on PYTHONPATH."""
import hashlib, json, warnings
import numpy as np
from tests.unit import _capability_sweep_support as fixtures

def digest(b):
    return hashlib.sha256(b).hexdigest()

def bits(x):
    if x is None:
        return None
    a = np.asarray(x)
    assert not a.dtype.hasobject
    return [str(a.dtype), a.shape, digest(a.tobytes())]

for kind in """binary weighted clustered missing projection_strata projection_repeated
projection_bootstrap fold_targeted_repeated iptw_repeats rr_tilt ltmle dose_response
survival_drtmle continuous_survival few_clusters constant_arm_cell""".split():
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        result = getattr(fixtures, "fit_" + kind)()
        nums, notes = {}, {}
        for name, e in result.estimates.items():
            b = getattr(e, "bootstrap", None)
            nums[name] = [bits(e.psi), bits(e.std_error if e.supplies_inference else e.plugin_std_error), bits(e.ci if e.supplies_inference else None), bits(e.influence_curve),
                          e.inference, e.support.label, bits(e.variance if e.supplies_inference else None),
                          bits(b.ci) if b is not None else None]
            notes[name] = repr((getattr(e, "cautions", None), getattr(e, "assumptions", None)))
        assert nums
        if kind=="missing":
            t = result.sensitivity.missingness(gamma=(-1.,0.,1.))
            table = t.to_frame()
            nums["tilt"] = bits(table[["psi","std_err","ci_lower","ci_upper"]].values)
            notes["tilt"] = str(t.summary())
        notes["summary"] = str(result.summary())
        notes["warnings"] = [(w.category.__name__,str(w.message)) for w in seen]
        print(json.dumps([kind, nums, notes]),flush=True)
