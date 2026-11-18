"""Each ic_gap control's statistic against the clause it must fail, on fresh review seeds."""
import numpy as np
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits
from tests.studies import mtp_density_tails_properties as P
from tests.studies import canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed

def gaps(case, n, draws, kind):
    out = []
    for d in range(draws):
        f = law.draw(case, n, stream_seed(study.STUDY, "review_gapctl", case, kind, n, d))
        out.append(fits.ic_gap(case, f, fits.fit_density(case, f, reading_kind=kind)))
    return np.array(out)

for name in study.GAP_GATED:
    g = gaps(name, 2000, 6, "pre_fix")
    print(f"{name} pre_fix 2,000: median {np.median(g):.3g} vs bound {P.GAP_BOUND_SMALL[name]} (min draw {g.min():.3g})")
g2 = gaps("G", 2000, 6, "pre_fix"); g20 = gaps("G", 20000, 3, "pre_fix")
print(f"G pre_fix fall: median20k/median2k = {np.median(g20)/np.median(g2):.3f} vs 0.6 (2k {np.round(g2,4)}, 20k {np.round(g20,4)})")
for name in ("C", "B", "U"):
    g = gaps(name, 20000, 3, "pre_fix")
    print(f"{name} pre_fix 20,000: gaps {np.round(g,4)} vs bound {P.GAP_BOUND_LARGE[name]}")
for name in law.SUPPORTED:
    g = gaps(name, 20000, 3, "support_ignored")
    print(f"{name} support_ignored 20,000: gaps {np.round(g,4)} vs bound {P.GAP_BOUND_LARGE[name]}")
    g = gaps(name, 2000, 6, "no_row_break")
    print(f"{name} no_row_break 2,000: median {np.median(g):.3g} vs bound {P.GAP_BOUND_SMALL[name]} (min {g.min():.3g})")
for name in study.GAP_GATED:
    g = gaps(name, 2000, 6, "shipped"); h = gaps(name, 20000, 3, "shipped")
    print(f"{name} shipped: 2k median {np.median(g):.4f} (bound {P.GAP_BOUND_SMALL[name]}), 20k max {h.max():.4f} (bound {P.GAP_BOUND_LARGE[name]}), fall {np.median(h)/np.median(g):.3f}")
