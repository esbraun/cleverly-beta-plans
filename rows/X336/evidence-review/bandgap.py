"""Finding 3: half-width of the t band of one coefficient over its interval's, by thin units."""
from common import *  # noqa
from cleverly.inference import simultaneous_bands
for K in (3, 4, 6, 8):
    r = point(*design(units(tuple(range(0, 3 * K, 3)))), terms=("V",)); e = named(r, "V")
    b = simultaneous_bands([e], band_reference="t").bands; lo, hi = next(iter(b.values()))
    try: n = next(iter(simultaneous_bands([e]).bands.values())); n = round((n[1]-n[0])/(e.ci[1]-e.ci[0]), 2)
    except Exception as x: n = type(x).__name__
    print(K, describe(e), "t band", round((hi - lo) / (e.ci[1] - e.ci[0]), 2), "normal", n)
