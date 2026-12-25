"""The reviewed cap test with only the 4,000-row citations of a tilt row kept: does it still pass?"""
from dataclasses import replace
from tests.unit import test_crowded_fits_registry as t
(row,) = [r for r in t.ROWS if r.rule == "contrast" and r.instrument == "missingness_tilt_interval"]
rec, = row.studies
alone = replace(row, studies=(replace(rec, cells=tuple(c for c in rec.cells if "/in_sample_4k/" in c)),))
print("cells kept", len(alone.cells))
try:
    t.test_each_cap_is_the_largest_of_its_cells(alone); print("passes")
except AssertionError as e:
    print("fails", str(e).splitlines()[0] if str(e) else "")
