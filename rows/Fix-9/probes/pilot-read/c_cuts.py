"""Log every empty-run decision of the grid's refinement on chosen C draws at 20,000.

For each candidate run in the upper refinement: its span, 2h, the local span of the TAIL_ROWS rows
inside it, the rows beyond it to the sample end (what the shipped rule counts) and the rows
beyond it up to the next empty run longer than 2h (the stretch it would leave), and whether the
shipped rule cuts it.
"""
import sys, itertools, math, warnings
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
import numpy as np
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_pilot as pilot
from cleverly.learners import density as dm

def log_runs(a):
    core = dm._equal_mass_edges(a, dm.default_density_bins(a.size), None)
    h = dm._width_cap(core); ordered = np.sort(a); median = np.median(a)
    out = []
    for lower, higher in itertools.pairwise(core):
        parts = math.ceil((higher - lower) / h - 1e-9)
        if parts <= 1: continue
        cuts = np.linspace(lower, higher, parts + 1)
        counts = np.array([dm._count(ordered, x, y) - (0 if j == parts - 1 else dm._count(ordered, y, y)) for j, (x, y) in enumerate(itertools.pairwise(cuts))])
        upper = 0.5 * (lower + higher) > median
        if not upper: continue
        runs = []; j = 0
        while j < parts:
            if counts[j] > 0: j += 1; continue
            stop = j
            while stop < parts and counts[stop] == 0: stop += 1
            runs.append((j, stop)); j = stop
        for idx, (j, stop) in enumerate(runs):
            x0, x1 = cuts[j], cuts[stop]
            below = int(np.searchsorted(ordered, x0, side="right"))
            local = x0 - ordered[max(below - dm.TAIL_ROWS, 0)]
            beyond = int(ordered.size - np.searchsorted(ordered, x1, side="left"))
            nxt = next((cuts[s] for s, t in runs[idx+1:] if cuts[t] - cuts[s] > 2*h), np.inf)
            stretch = dm._count(ordered, x1, nxt) if np.isfinite(nxt) else beyond
            factor = dm.THIN_STRETCH_FACTOR if beyond < dm.TAIL_ROWS else 1.0
            cut = (x1 - x0 > 2*h) and (x1 - x0 > factor*local)
            if x1 - x0 > 2*h:
                out.append(f"  core [{lower:.2f},{higher:.2f}] run [{x0:.3f},{x1:.3f}] len {x1-x0:.3f} 2h {2*h:.3f} local {local:.3f} (3x {3*local:.3f}) beyond-end {beyond} beyond-stretch {stretch} -> shipped cut {cut}")
    return core, out

for r in [int(x) for x in sys.argv[1:]]:
    a = law.draw("C", 20_000, pilot.seed("ic_gap_tail_C_n20000", r))["A"].to_numpy()
    core, lines = log_runs(a)
    edges = dm.bin_edges(a, dm.default_density_bins(a.size))
    up = edges[edges > 4.5]
    print(f"draw {r}: last core edges {np.round(core[-3:],3).tolist()}")
    print("  edges > 4.5:", np.round(up, 3).tolist())
    print("  counts:", [dm._count(np.sort(a), x, z) for x, z in zip(up[:-1], up[1:])])
    print("\n".join(lines))
