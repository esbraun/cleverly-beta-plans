"""Apply one change to a live function, run the witness and restore it."""
from pathlib import Path
import inspect
import textwrap
import warnings
from unittest.mock import patch
import pytest
import cleverly
from cleverly.estimators import iptw, base
from cleverly.inference import influence as inf, results, _hidden as hidden, multiplier
from tests.studies import canonical_adaptive_iptw_pairing as pair
from tests.unit import test_hidden_flag as flag, test_hidden_variance_refits as refit
from tests.unit import test_adaptive_iptw_repeats as ai, test_policy_ratio_interval as ratio
from tests.unit import test_adaptive_iptw_pairing_design as pairing
warnings.filterwarnings("ignore")
print(Path(cleverly.__file__).parts[-4:])
def run(label, obj, name, old, new, witness, *args):
    original=getattr(obj,name)
    src=textwrap.dedent(inspect.getsource(original))
    assert old in src,old
    scope=dict(original.__globals__, first_g={})
    exec("from __future__ import annotations\n"+src.replace(old,new,1),scope)
    if label == "draw zero":
        from types import FunctionType
        func = scope[name]
        scope[name] = FunctionType(func.__code__,original.__globals__,name,func.__defaults__)
        scope[name].__kwdefaults__ = func.__kwdefaults__
    def test():
        with pytest.MonkeyPatch.context() as mp:
            witness(*([mp] if 'monkeypatch' in inspect.signature(witness).parameters else []),*args)
    test()
    with patch.object(obj,name,scope[name]):
        try:
            test()
        except AssertionError:
            print(label,witness.__name__,*args,"failed as required",flush=True)
        else:
            raise RuntimeError(label)
    assert getattr(obj,name) is original
for label,old,new in [
    ("initial","initial = self.form == \"one_step\"","initial = True"),
    ("omit R","key.spec.target[rows] - regression","key.spec.target[rows]"),
    ("double p","key.spec.target[rows] - regression","key.spec.target[rows]*chances[cell]-regression"),
]:
    run(label,iptw.AdaptiveIPTW,"_assemble",old,new,refit.test_reduced_keys,"targeted")
run("reverse correction",iptw,"_owner_values","x_rows - d_rows","x_rows + d_rows",refit.test_reduced_keys,"one_step")
run("ignore second load",inf,"adaptive_variance"," - zero.load[keep, level]","",refit.test_reduced_keys,"targeted")
run("relative alone",hidden,"adaptive_variance","prediction_atol=1e-10","prediction_atol=0.",flag.test_adaptive_prefixes)
run("drop split",flag,"median_estimates","parts = [report[name] for report in per_repeat]","parts = [report[name] for report in per_repeat][1:]",flag.test_complete_split_variance)
run("gate twice",flag,"median_estimates","variance = _median_adjusted_variance(points, [part._split_variance for part in parts])","variance = _median_adjusted_variance(points, [part.variance for part in parts]) if np.median([x._hidden_factor for x in parts])<=1.3 else _median_adjusted_variance(points,[part._split_variance for part in parts])",flag.test_complete_split_variance)
run("node variances",ratio,"hidden_variance","np.sqrt(parts).sum() ** 2","parts.sum()",ratio.test_factor_and_paths)
run("transform after pooling",inf,"median_estimates","variance = _median_adjusted_variance(points, [part._split_variance for part in parts])","variance = _median_adjusted_variance(np.asarray([x.psi for x in parts]), [x.psi**2*x._split_variance for x in parts])/psi**2",ratio.test_median_complete)
run("full SE",multiplier,"_critical_std_error","if estimate._split_base is not None:","if False:",refit.test_direct_median_band)
run("draw zero",base,"median_derived","unmapped = results","results = [replace(part, _adaptive_pair=results[0]._adaptive_pair) for part in results]\n    unmapped = results",ai.test_shared_follower_difference,5)
run("pre-retarget",iptw.AdaptiveIPTW,"_assemble","effective[cell] = g","g = first_g.setdefault((code, int(column[0])), g)\n                effective[cell] = g",refit.test_policy_replay,"stochastic")
run("addition only",results,"_input_reason","item._added or item._split_added","item._added",ai.test_shared_follower_difference,5)
run("omit T",pair,"variance_multiplier",'added = getattr(estimate, "_added", 0.0)','added = 0.',pairing.test_agreement_isolates_curve)
