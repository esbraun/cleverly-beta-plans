"""The 8 C tail draws on the pre-fix route (equal-mass histogram) and the classifier route.
usage: c_routes.py pre_fix|classifier DRAW..."""
import sys, warnings, time
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits, mtp_density_tails_pilot as pilot
route = sys.argv[1]
for r in map(int, sys.argv[2:]):
    f = law.draw("C", 20_000, pilot.seed("ic_gap_tail_C_n20000", r)); t = time.time()
    fit = fits.fit_density("C", f, reading_kind="pre_fix") if route == "pre_fix" else fits.fit_classifier("C", f)
    print(route, r, f"ic_gap {fits.ic_gap('C', f, fit):.4f} ratio_error {fits.ratio_error('C', fit.ratio, f):.4f} ({time.time()-t:.0f}s)", flush=True)
