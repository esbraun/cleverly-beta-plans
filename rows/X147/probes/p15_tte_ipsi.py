"""available_methods lists ipsi on a TimeToEvent RegimeContrast, which refuses at every setting."""
import warnings; warnings.filterwarnings("ignore")
from cleverly import CausalStudy, TimeToEvent, RegimeContrast
from cleverly.datasets import make_point_survival
from _common import run
sframe, _ = make_point_survival(n=400, seed=4, n_times=4)
eff = CausalStudy(sframe, design=TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4))).identify(RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(2, 4)))
print([ (m.name, m.available) for m in eff.available_methods()])
run("ipsi defaults planned_fits", lambda: eff.planned_fits("ipsi"))
run("ipsi defaults estimate (in sample)", lambda: eff.estimate("ipsi", cross_fit=False))
