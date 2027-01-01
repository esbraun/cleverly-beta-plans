"""Run in memory from workspace root. No library file is rewritten."""
import sys
from pathlib import Path
from types import ModuleType

import cleverly
from cleverly.inference import thin_data
from tests.unit import test_thin_data as tests

sys.stdout.reconfigure(newline="\n")
assert Path(cleverly.__file__).resolve() == Path("tmle/src/cleverly/__init__.py").resolve()
print("import verified in tmle")
src = Path(thin_data.__file__).read_text(encoding="utf8")
test = Path(tests.__file__).read_text(encoding="utf8")
for tag, module, before, after, case in [
    ("target replaced",src,"else share * error / nse","else _prefix(c, g*rho, c*g, 1.) * error / nse","limited_prefix"),
    ("limited chance half",test,"half_weight_followers(c, g)","half_weight_followers(c, limited)","limited_prefix"),
    ("limited chance shift",test,"shift(c, g, h, 1.0, nse, rho)","shift(c, limited, h, 1.0, nse, rho)","limited_prefix"),
    ("stay dropped",src,"g if rho == 1.0 else g * rho","g","limited_prefix"),
    ("whole block",src,"* (target - before) / blocks[j]","","limited_prefix"),
    ("row order",src,"rank[1:] < rank[:-1] * (1 - 1e-9)","rank[1:] <= rank[:-1]","limited_prefix"),
    ("four SD",src,"2 * float(y.std())","4 * float(y.std())","one_follower_alone"),
    ("double weight",test,"h / limited * observation","h / limited * observation**2","limited_prefix"),
    ("net bias",src,"bias = max((pos", "bias = abs(w.sum()) # max((pos","directional_limits"),
    ("ignore stored reach",src,"return reach","return 0.","directional_limits"),
]:
    assert before in module, tag
    mutant = module.replace(before,after,1)
    suite = ModuleType("witness")
    exec(mutant if module is test else test, suite.__dict__)
    if module is src:
        counts = ModuleType("cleverly.inference.mutant")
        counts.__package__ = thin_data.__package__
        exec(mutant,counts.__dict__)
        suite.counts = counts
    try:
        getattr(suite, "test_"+case)()
    except AssertionError:
        print(tag,case,"caught")
    else:
        raise AssertionError(tag)
