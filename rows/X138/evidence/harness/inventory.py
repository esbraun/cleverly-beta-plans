import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "probes"))
import p02d_calibrate as h

h.seed_of = lambda *args: 0
l, b, t, p, e = h.inventory()
print(len(b))
