"""How often do the undetected mutants (M1, M2, M5) and the fixed-point rule move real grids?"""
import inspect
import sys
import textwrap
import zlib

import numpy as np

from cleverly.learners import density as d

sys.path.insert(0, "/tmp/claude-0/-home-user/57f9befc-800a-5908-bb6c-e39c6dfb5d8b/scratchpad")
import edgediff_laws as L  # noqa: E402

shipped_refine = d._refine
shipped_rb = d._rows_beyond
src = textwrap.dedent(inspect.getsource(shipped_refine))
wide_src = "if cuts[q] - cuts[p] > max(2.0 * h, _local_span(ordered, cuts[p], cuts[q], upper))"


def variant(repl):
    ns = dict(vars(d))
    exec(src.replace(wide_src, repl), ns)
    return ns["_refine"]


def farthest(ordered, x0, x1, upper, wide):
    if upper:
        ends = [lo for lo, _ in wide if lo >= x1]
        return d._count(ordered, x1, max(ends)) if ends else shipped_rb(ordered, x0, x1, upper, [])
    ends = [hi for _, hi in wide if hi <= x0]
    return d._count(ordered, min(ends), x0) if ends else shipped_rb(ordered, x0, x1, upper, [])


# The fixed-point rule: count to the nearest run that is actually cut, deciding runs from the
# outer end inward (the stretch a cut would really leave).
fixed_src = src.replace(
    "        stretches: list[tuple[str, int, int]] = []\n        start = 0\n        for j, stop in runs:",
    "        cutset = []\n"
    "        for j, stop in (runs[::-1] if upper else runs):\n"
    "            x0, x1 = float(cuts[j]), float(cuts[stop])\n"
    "            beyond = _rows_beyond(ordered, x0, x1, upper, cutset)\n"
    "            factor = THIN_STRETCH_FACTOR if beyond < TAIL_ROWS else 1.0\n"
    "            if x1 - x0 > 2.0 * h and x1 - x0 > factor * _local_span(ordered, x0, x1, upper):\n"
    "                cutset.append((x0, x1))\n"
    "        cutset = set(cutset)\n"
    "        stretches: list[tuple[str, int, int]] = []\n        start = 0\n        for j, stop in runs:",
)
fixed_src = fixed_src.replace(
    "            beyond = _rows_beyond(ordered, x0, x1, upper, wide)\n"
    "            factor = THIN_STRETCH_FACTOR if beyond < TAIL_ROWS else 1.0\n"
    "            if x1 - x0 > 2.0 * h and x1 - x0 > factor * _local_span(ordered, x0, x1, upper):",
    "            if (x0, x1) in cutset:",
)
assert "cutset" in fixed_src and "if (x0, x1) in cutset:" in fixed_src
ns = dict(vars(d))
exec(fixed_src, ns)
FIXED = ns["_refine"]

VARIANTS = {
    "M1 any run stops": (variant("if True"), shipped_rb),
    "M5 wide=2h only": (variant("if cuts[q] - cuts[p] > 2.0 * h"), shipped_rb),
    "M2 farthest": (shipped_refine, farthest),
    "fixed-point rule": (FIXED, shipped_rb),
}

R = int(sys.argv[1])
for name, f in L.LAWS.items():
    for n in (2_000, 20_000):
        moved = dict.fromkeys(VARIANTS, 0)
        for r in range(R):
            rng = np.random.default_rng([20261114, zlib.crc32(name.encode()), n, r])
            a = f(rng, n)
            b = d.default_density_bins(n)
            e = d.bin_edges(a, b)
            for tag, (ref, rb) in VARIANTS.items():
                d._refine, d._rows_beyond = ref, rb
                try:
                    e2 = d.bin_edges(a, b)
                finally:
                    d._refine, d._rows_beyond = shipped_refine, shipped_rb
                moved[tag] += int(e.shape != e2.shape or not np.array_equal(e, e2))
        print(f"{name:18s} n={n:6d} " + "  ".join(f"{k}: {v}" for k, v in moved.items()), flush=True)
