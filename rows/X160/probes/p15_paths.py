"""T11, C2 path agreement: random_state reproduces; max_memory_bytes never changes a draw; n_jobs
does not change the curve; save/load round trip of rank_exposures result (if offered)."""

import warnings

import numpy as np

from _tc import curve, effect_of, tc_frame

warnings.simplefilter("ignore")
f = tc_frame(3000, seed=21)
e = effect_of(f)
a = curve(e, random_state=3)
b = curve(e, random_state=3)
fa, fb = a.to_frame(), b.to_frame()
print("same random_state equal:", fa.equals(fb))
c = curve(e, random_state=3, max_memory_bytes=2_000_000)
d = (c.to_frame()[["estimate", "std_error", "band_lower"]] - fa[["estimate", "std_error", "band_lower"]]).abs().max()
print("max_memory_bytes=2e6 vs None max diff:\n", d.to_string())
try:
    curve(e, random_state=3, max_memory_bytes=10_000)
    print("max_memory_bytes=1e4: ran")
except Exception as ex:  # noqa: BLE001
    print("max_memory_bytes=1e4:", type(ex).__name__, str(ex)[:160])
j = curve(e, random_state=3, n_jobs=2)
d = (j.to_frame()[["estimate", "std_error"]] - fa[["estimate", "std_error"]]).abs().max()
print("n_jobs=2 max diff:", d.to_dict())
z = curve(e, random_state=4)
print("other random_state moves the SE only:",
      float((z.to_frame().estimate - fa.estimate).abs().max()), float((z.to_frame().std_error - fa.std_error).abs().max()))
for obj, name in ((a, "TargetingCurve"),):
    print(name, "has save:", hasattr(obj, "save"))
