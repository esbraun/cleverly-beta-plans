import time
import warnings

import pandas as pd

import cleverly
from tests.studies import mar_attributable_properties as p

assert "beta-f20" in cleverly.__file__
warnings.simplefilter("ignore")
payloads = p._payloads(budget=1)
print(len(payloads), "payloads")
rows = []
for (payload,) in payloads:
    t = time.time()
    out = p._fit_replication(payload)
    print(payload[0], payload[1], payload[3], f"{time.time() - t:.2f}s", len(out))
    rows.extend(out)
frame = pd.DataFrame(rows)
print(frame.groupby(["property", "cell"]).size())
cells = p.declared_cells()
print(len(cells), "declared cells")
keys = {(c.dgp.name, c.seed) for c in cells}
assert len(keys) == len(cells)
