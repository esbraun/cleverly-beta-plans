"""Run with the checkout and its src on PYTHONPATH. Use the public probe's first draw."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "probes"))
from base import fit
from screen import sample

data, _, p = sample("600-0.5-d", 7422937900001)
for shift, expected in [(0, (1.1533, 0.8333, 1.4718)), (7, (1.1434, 0.8170, 1.4663))]:
    y = data.Y + shift
    if "--centre" in sys.argv:
        y = y - y.mean()
    result, warnings = fit(data.assign(Y=y), p, True)
    e = result.estimates["ate"]
    actual = (e.psi, *e.ci)
    stop = result.extra["adaptive_iptw"].stop
    print(shift, stop, actual, warnings)
    assert stop == "tolerance"
    assert all(abs(a - b) <= 0.0001 for a, b in zip(actual, expected, strict=True))
