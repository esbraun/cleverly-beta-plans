import warnings, traceback
warnings.simplefilter("ignore")
from tests.unit import _longitudinal_repeats_support as s
r = s.ltmle(s.frame())
for call in [lambda: r.sensitivity.benchmark(["W"]), lambda: r.sensitivity.benchmark()]:
    try:
        call()
    except Exception as e:
        traceback.print_exc()
print([ (c.operation, c.available, c.reason) for c in r.sensitivity.capabilities()] if hasattr(r.sensitivity,'capabilities') else dir(r.sensitivity))
