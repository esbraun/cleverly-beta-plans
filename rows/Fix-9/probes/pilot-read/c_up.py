"""Draws whose gap the branch grid raises: edges, counts and the top gap rows, both grids."""
import sys, importlib.util, warnings
sys.path.insert(0, "/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
import numpy as np
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits, mtp_density_tails_pilot as pilot
from cleverly.learners import density as new
spec = importlib.util.spec_from_file_location("cleverly.learners._density_shipped", "/home/user/cleverly-beta-plans/rows/Fix-9/probes/pilot-read/density_shipped.py")
old = importlib.util.module_from_spec(spec); old.__package__ = "cleverly.learners"; sys.modules[spec.name] = old; spec.loader.exec_module(old)
br = new._refine
for r in map(int, sys.argv[1:]):
    f = law.draw("C", 20_000, pilot.seed("ic_gap_tail_C_n20000", r)); w1, w2, a, _ = law.columns(f)
    r0 = fits.true_ratio("C", a, w1, w2)
    for tag, ref in (("shipped", old._refine), ("branch", br)):
        new._refine = ref
        fit = fits.fit_density("C", f); g = fit.influence_curve - fits.eif("C", f)
        e = new.bin_edges(a, new.default_density_bins(a.size)); new._refine = br
        o = np.argsort(-g**2)
        print(f"draw {r} {tag}: gap {np.std(g)/fits.efficiency_sd('C'):.4f} bins {e.size-1}")
        for i in o[:4]:
            print(f"   a={a[i]:.3f} share {g[i]**2/np.sum(g**2):.3f} r_n={fit.ratio[i]:.3f} r0={r0[i]:.3f}")
        hi = e[e > np.quantile(a, 0.995)]; lo = e[e < np.quantile(a, 0.005)]
        for name, z in (("low", lo), ("high", hi)):
            print(f"   {name} edges", np.round(z, 3).tolist())
            print(f"   {name} counts", [int(np.sum((a >= x) & (a < y))) for x, y in zip(z[:-1], z[1:])])
    print("   doses <q.002", np.round(np.sort(a)[:12], 3).tolist())
    print("   doses >q.998 (excl far)", np.round(np.sort(a[a < 12])[-12:], 3).tolist(), "far", int(np.sum(a >= 12)))
