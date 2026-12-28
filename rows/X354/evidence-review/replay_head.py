"""Does the shipped capture code accept a fit of this library? Argument: tree."""
import sys; r = sys.argv[1]; sys.path[:0] = [r + "/src", r]
import warnings; warnings.simplefilter("ignore")
from tests.studies import curve_levels_replay as c, point_survival_properties as p
for side in ("base", "head"):
    for i in (0, 84):
        try: c._capture(p, i, side, dict(stage="", warnings=[], fit_warnings=[])); print(side, i, "captured")
        except Exception as e: print(side, i, type(e).__name__, e)
