"""Does rule (a) move the longitudinal default route's pilot draws?  One calibration_LTMLE
pilot draw fitted under rule (a) and under the parent's both-sides observed range.
usage: ltmle_parent.py REPLICATE"""
import sys, warnings
sys.path.insert(0, "/home/user/cleverly-tmle"); sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/Fix-9/probes/rule-a")
warnings.simplefilter("ignore")
import numpy as np
import cleverly.longitudinal.sequential as sequential
from steps_rules import observed_range
from tests.studies import mtp_density_tails_fits as fits, mtp_density_tails_pilot as pilot
r = int(sys.argv[1])
frame = fits.draw_longitudinal(2_000, pilot.seed("calibration_LTMLE", r))
real = sequential._policy_steps
out = {}
for rule in ("a", "parent"):
    sequential._policy_steps = real if rule == "a" else observed_range(real)
    res = fits.fit_longitudinal("LTMLE", frame)
    out[rule] = {e: (float(res[e].psi), float(res[e].std_error)) for e in fits.LONGITUDINAL_ESTIMANDS}
sequential._policy_steps = real
for e in fits.LONGITUDINAL_ESTIMANDS:
    (pa, sa), (pp, sp) = out["a"][e], out["parent"][e]
    print(r, f"{e:40s} psi a-parent {pa-pp:+.2e}  se a/parent {sa/sp:.6f}", flush=True)
