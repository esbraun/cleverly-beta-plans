"""Replay just the two fixed point contrast examples and capture contrast warnings."""
from pathlib import Path
import sys
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrast_review import point, point_contrasts, emit

for name, options in (("ordinary", {}), ("truncated", {"g_bounds": (.35, .65)})):
    with warnings.catch_warnings(record=True) as fit_warnings:
        warnings.simplefilter("always")
        fit = point(**options)
    with warnings.catch_warnings(record=True) as contrast_warnings:
        warnings.simplefilter("always")
        point_contrasts(fit, name)
    emit(case=name, fit_warnings=[[w.category.__name__, str(w.message)] for w in fit_warnings],
         contrast_warnings=[[w.category.__name__, str(w.message)] for w in contrast_warnings])
