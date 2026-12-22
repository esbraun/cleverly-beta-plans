"""Compare two outputs of eq.py exactly: python eq_compare.py RUN.pkl HEAD.pkl

DRTMLE calibrated its variance at the run commit and does not now, so its default fits are expected
to differ, and must. With the calibration off at the run commit they must be equal."""

import pickle
import sys
from pathlib import Path

DR = "DRTMLE_scale"
a, b = (pickle.loads(Path(path).read_bytes()) for path in sys.argv[1:3])
assert a.keys() == b.keys()


def compare(jobs):
    moved, values = [], 0
    for job in jobs:
        rows = a[job]
        assert not isinstance(rows, str), (job, rows)
        assert rows.keys() == b[job].keys()
        for name, row in rows.items():
            # the study saves `concentrated` since the registration; the run commit does not
            assert row.keys() == b[job][name].keys() - {"concentrated"}
            for field, value in row.items():
                values += 1
                if repr(value) != repr(b[job][name][field]):
                    moved.append((job, name, field))
    print(f"  {len(jobs)} fits, {values} values, {len(moved)} differ")
    return moved


print("every cell but", DR, "(must be equal)")
same = compare([j for j in a if j[0] != DR])
print(DR, "with the calibration off at the run commit (must be equal)")
off = compare([j for j in a if j[0] == DR and j[2]])
print(DR, "as the run commit shipped it (expected to differ)")
default = compare([j for j in a if j[0] == DR and not j[2]])
fields = {field for _job, _name, field in default}
print("  fields that differ:", sorted(fields))
estimates = fields & {"est", "psi", "estimate"}
sys.exit(bool(same or off or estimates or not default))
