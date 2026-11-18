"""Law C at 20,000: the runs of the top core bin on given draws, with local spans and counts.

Also counts, over the 3,000 tail-pilot seeds, how often the fixed-point rule differs."""
import itertools
import math
import sys

import numpy as np

from cleverly.learners import density as d
from tests import mtp_density_tails_law as law
from tests.studies import canonical_mtp_density_tails as study
from tests.studies import mtp_density_tails_pilot as pilot
from tests.studies.evidence.seeds import stream_seed


def describe(a, tag):
    b = d.default_density_bins(a.size)
    core = d._equal_mass_edges(a, b, None)
    h = d._width_cap(core)
    o = np.sort(a)
    med = float(np.median(a))
    print(f"== {tag}: K={b} h={h:.4f} rows/core={a.size / b:.0f} far rows={int(np.sum(a > 12))}")
    for lower, higher in itertools.pairwise(core):
        parts = math.ceil((higher - lower) / h - 1e-9)
        if parts <= 1 or 0.5 * (lower + higher) < 4:
            continue
        cuts = np.linspace(lower, higher, parts + 1)
        counts = np.array(
            [
                d._count(o, x, y) - (0 if j == parts - 1 else d._count(o, y, y))
                for j, (x, y) in enumerate(itertools.pairwise(cuts))
            ]
        )
        upper = 0.5 * (lower + higher) > med
        j = 0
        while j < parts:
            if counts[j] > 0:
                j += 1
                continue
            stop = j
            while stop < parts and counts[stop] == 0:
                stop += 1
            x0, x1 = cuts[j], cuts[stop]
            loc = d._local_span(o, x0, x1, upper)
            if x1 - x0 > 2 * h:
                old_b = int(o.size - np.searchsorted(o, x1, side="left"))
                print(
                    f"   run [{x0:.3f}, {x1:.3f}] len {x1 - x0:.3f} local {loc:.3f}"
                    f" ratio {(x1 - x0) / loc:.2f} beyond-to-end {old_b}"
                )
            j = stop
    e = d.bin_edges(a, b)
    hi = e[e > 5.5]
    print("   edges", np.round(hi, 3).tolist())
    print("   counts", [int(np.sum((a >= x) & (a < y))) for x, y in itertools.pairwise(hi)])


for r in (2122, 2107, 1241):
    describe(law.draw("C", 20_000, pilot.seed("ic_gap_tail_C_n20000", r))["A"].to_numpy(), f"pilot {r}")
describe(
    law.draw("C", 20_000, stream_seed(study.STUDY, "pilot_read_fresh", "C", 20_000, 968))["A"].to_numpy(),
    "fresh 968",
)
