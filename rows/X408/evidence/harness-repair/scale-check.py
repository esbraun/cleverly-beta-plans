"""Check made after the last edit, not by it. Library results of development fits, one step of the point.

For each result on each interval scale, the point (and the means of a difference, in
opposite directions) moves by one floating-point step up and down, and the library
gives the limits and the p-value. The comparator must accept each pair, and must reject it with one value 1.1e-9 off.
Run with the harness folder as first argument, thread, kernel and hash settings as for the harness.
"""

import dataclasses as dc
import math
import sys
from collections import Counter, defaultdict

harness = sys.argv[1]
sys.path.append(harness)
KEYS = (
    "ci_lower",
    "ci_upper",
    "plugin_interval_lower",
    "plugin_interval_upper",
    "p_value",
)
total = defaultdict(Counter)
largest = defaultdict(float)
method, count = sys.argv[2], int(sys.argv[3])
sys.argv = ["worker.py", "dev", method, "0", "build", "unused", "development"]
import worker as w
from comparator import gaps
from expected import sample
from schedule import b_seed

plain = w.snapshot
held = []


def keep(e):
    held.append(e)
    return plain(e)


w.snapshot = keep
for part in (0, 1):
    for i in range(count):
        d, m = sample(b_seed("dev", part, i), method)
        w.fit(d, m, False)
for e in held:
    base = plain(e)
    scale = e.interval_scale if e.supplies_inference else "withheld " + e.interval_scale
    c = total[scale]
    c["results"] += 1
    for way in (-math.inf, math.inf):
        change = {"psi": math.nextafter(float(e.psi), way)}
        if e.components:
            change["components"] = tuple(
                dc.replace(p, psi=math.nextafter(float(p.psi), way * (1 - 2 * j)))
                for j, p in enumerate(e.components)
            )
        moved = plain(dc.replace(e, **change))
        c["steps"] += 1
        if moved["psi"] == base["psi"]:
            c["point did not move"] += 1
            continue
        for k in KEYS:
            x, y = base["display"].get(k), moved["display"].get(k)
            if isinstance(x, float) and isinstance(y, float):
                largest[scale, k == "p_value"] = max(
                    largest[scale, k == "p_value"], abs(x - y)
                )
        try:
            gaps("hazard", base, moved, Counter())
            c["accepted"] += 1
        except AssertionError as err:
            c[f"rejected: {err}"] += 1
        for k in KEYS:
            if isinstance(moved["display"].get(k), float):
                bad = {
                    **moved,
                    "display": {**moved["display"], k: base["display"][k] + 1.1e-9},
                }
                still = {
                    **base,
                    "display": {
                        **base["display"],
                        k: math.nextafter(base["display"][k], 9),
                    },
                }
                for name, pair in (
                    ("1.1e-9 off", bad),
                    ("changed without a move", still),
                ):
                    try:
                        gaps("hazard", base, pair, Counter())
                        c["MISSED " + name] += 1
                    except AssertionError:
                        c["caught " + name] += 1
print(method, 2 * count, "development samples")
for scale, c in sorted(total.items()):
    print(
        scale,
        dict(c),
        "largest limit move %.1e, p-value move %.1e"
        % (largest[scale, False], largest[scale, True]),
    )
