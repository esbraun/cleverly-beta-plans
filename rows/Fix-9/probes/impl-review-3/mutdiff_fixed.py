"""How often do the undetected mutants (M1, M2, M5) and the fixed-point rule move real grids?"""
import inspect
import sys
import textwrap
import zlib

import numpy as np

from cleverly.learners import density as d

sys.path.insert(0, "/tmp/claude-0/-home-user/57f9befc-800a-5908-bb6c-e39c6dfb5d8b/scratchpad")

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

