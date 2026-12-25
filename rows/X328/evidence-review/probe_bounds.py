"""Bound limits on three fits: the numbers, to compare between two versions, and a saved result."""
import pickle, warnings
warnings.simplefilter("ignore")
import numpy as np
from cleverly.sensitivity import omitted_variable as ov
from tests.studies import ovb_limit_coverage as o, _learned_rule_ovb_limits_law as l
from tests.studies.evidence.seeds import stream_seed
def show(tag, r, name):
    for x in (r, pickle.loads(pickle.dumps(r))):
        b = ov.omitted_variable_bounds(x, name, cf_y=.1, cf_d=.1, rho=1.0)
        v = [repr(float(getattr(b, k))) for k in dir(b) if not k.startswith("_") and isinstance(getattr(b, k), (float, np.floating))]
        print(tag, name, repr(float(x[name].psi)), repr([float(z) for z in x[name].ci]) if hasattr(x[name], "ci") else "", *v)
    print("READ", tag, b.limit_reading.licensed)
for c in ("O1", "O2"):
    frame, _ = o.draw_from_seed(c, 2000, 5)
    f = o.fit(c, frame); lab = list(o.CELLS[c].parameters)[0]
    r, name = o.parameter_result(c, f, lab); show(c, r, name)
r = l.fit("S1", l.draw("S1", l.N, 11), 5); pa = l.PARAMETERS["S1"][0]
show("S1", l.result_of(r, "S1", pa), pa.name)
