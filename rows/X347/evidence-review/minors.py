"""The two test minors. B2: the projection with and without the exclusion, end to end and on two given levels. B3: the critical value with zero standard errors."""
from dataclasses import replace
from support import *
import cleverly.longitudinal.estimator as est
from cleverly.inference.bootstrap import studentized_critical_value as cv
os.environ["X347"] = "drop"; keep = est._project_fits
def leave_in(fits):
    out, moves = keep({k: replace(v, hazard_barred=False) for k, v in fits.items()})
    return {k: replace(v, hazard_barred=fits[k].hazard_barred) for k, v in out.items()}, moves
y1 = np.zeros(400); y1[f[:160]] = 1; y1[n[::5]] = 1; y2 = y1.copy(); y2[f] = 1; y2[n[1::5]] = 1
d = pd.DataFrame(dict(W=W, A=A, Y1=y1, Y2=y2))
for name, fn in (("exclusion", keep), ("left in", leave_in)):
    est._project_fits = fn
    r = ltmle({"rule": rule, "ctl": 0}, "ctl", [1, 2], isotonic=True, node_bounds={2: (0., .1)}).fit(d, outcome=["Y1", "Y2"], treatment="A", baseline=["W"])
    print("T7 law,", name, {k: v[:3:2] for k, v in table(r).items() if k.startswith("risk_regimen[rule")})
two = {k: v for k, v in r.fits.items() if "rule" in str(k)}
two = {k: replace(v, psi_scaled=.8 if v.horizon == 1 else .55, hazard_barred=v.horizon == 2) for k, v in two.items()}
for name, fn in (("exclusion", keep), ("left in", leave_in)): print("levels .80 and excluded .55,", name, [round(v.psi_scaled, 4) for v in fn(two)[0].values()])
for z in (0, 1, 2, 3, 4, 5, 20):
    s = np.ones((40, 1)); s[:z] = 0
    print(z, "zero standard errors:", {a: cv(np.array([0.]), np.arange(1., 41.)[:, None], s, alpha=a) for a in (.05, .1)})
