"""Mutations of _rows_beyond / wide at 9debbd19, read on the W4 witnesses and on own cases.

Run from the extracted new tree with PYTHONPATH=<tree>/src:<tree>.
"""
import sys
import zlib

import numpy as np
from scipy import stats

from cleverly.learners import density as d
from tests.unit import test_density_reconstruction as t

TAIL = d.TAIL_ROWS
shipped_rows_beyond = d._rows_beyond
shipped_refine = d._refine


def farthest(ordered, x0, x1, upper, wide):
    if upper:
        ends = [lo for lo, _ in wide if lo >= x1]
        return d._count(ordered, x1, max(ends)) if ends else shipped_rows_beyond(ordered, x0, x1, upper, [])
    ends = [hi for _, hi in wide if hi <= x0]
    return d._count(ordered, min(ends), x0) if ends else shipped_rows_beyond(ordered, x0, x1, upper, [])


def wrong_side(ordered, x0, x1, upper, wide):
    return shipped_rows_beyond(ordered, x0, x1, not upper, wide)


def two_clusters(r, lower):
    """Gaussian body, moved extreme at r local spans, then cluster1 (25 rows) and cluster2 (25)."""
    n = 20_000
    base = stats.norm.ppf((np.arange(1, n - 50 + 1) - 0.5) / (n - 50))
    local = base[-2] - base[-2 - TAIL]
    base[-1] = base[-2] + r * local
    c1 = base[-1] + 6.0 + np.linspace(0.0, 0.3, 25)
    c2 = base[-1] + 12.0 + np.linspace(0.0, 0.3, 25)
    a = np.concatenate([base, c1, c2])
    return (-a, -base[-1]) if lower else (a, base[-1])


def own_problems():
    found = []
    for lower in (False, True):
        for r in (1.5, 2.5, 3.5, 5.0):
            a, moved = two_clusters(r, lower)
            edges = d.bin_edges(a, d.default_density_bins(a.size))
            counts = np.histogram(a, edges)[0]
            at = int(np.searchsorted(edges, moved, side="right") - 1)
            if r < 3.0 and counts[at] < TAIL:
                found.append(f"two-cluster r={r} lower={lower}: ordinary spacing left {counts[at]}")
            if r > 3.0 and counts[at] != 1:
                found.append(f"two-cluster r={r} lower={lower}: far dose shares {counts[at]}")
    return found


def run(tag):
    out = {
        "W4f": t._thin_stretch_problems(),
        "W4g": t._cluster_problems(),
        "own two-cluster": own_problems(),
    }
    print(f"--- {tag}")
    for k, v in out.items():
        print(f"   {k}: {len(v)} problems {v[:3]}")


run("shipped 9debbd19")

d._rows_beyond = farthest
run("M2 farthest wide run instead of nearest")
d._rows_beyond = wrong_side
run("M4 count on the inner side")
d._rows_beyond = shipped_rows_beyond

# M1 and M3 change the 'wide' predicate inside _refine: patch _local_span as seen by the
# wide-list comprehension only, by swapping the source.
import inspect  # noqa: E402
import textwrap  # noqa: E402

src = textwrap.dedent(inspect.getsource(shipped_refine))
wide_src = (
    "if cuts[q] - cuts[p] > max(2.0 * h, _local_span(ordered, cuts[p], cuts[q], upper))"
)
assert wide_src in src
for tag, repl in (
    ("M1 every empty run stops the count", "if True"),
    (
        "M3 wide at factor 3",
        "if cuts[q] - cuts[p] > max(2.0 * h, 3.0 * _local_span(ordered, cuts[p], cuts[q], upper))",
    ),
    ("M5 wide needs only 2h", "if cuts[q] - cuts[p] > 2.0 * h"),
):
    ns = dict(vars(d))
    exec(src.replace(wide_src, repl), ns)
    d._refine = ns["_refine"]
    run(tag)
    d._refine = shipped_refine
