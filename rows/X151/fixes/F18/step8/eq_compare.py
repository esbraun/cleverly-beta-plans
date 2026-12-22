"""Compare two outputs of eq.py exactly: python eq_compare.py RUN.pkl HEAD.pkl"""

import pickle
import sys
from pathlib import Path

a, b = (pickle.loads(Path(path).read_bytes()) for path in sys.argv[1:3])
assert a.keys() == b.keys()
moved, values = [], 0
for job, rows in a.items():
    assert not isinstance(rows, str), (job, rows)
    assert rows.keys() == b[job].keys()
    for name, row in rows.items():
        # the study saves `concentrated` since the registration; the run commit does not
        assert row.keys() == b[job][name].keys() - {"concentrated"}
        for field, value in row.items():
            values += 1
            if repr(value) != repr(b[job][name][field]):
                moved.append((job, name, field))
print(f"{len(a)} fits, {values} values, {len(moved)} differ", moved[:10])
sys.exit(bool(moved))
