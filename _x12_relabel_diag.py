import subprocess, io, sys
import numpy as np, pandas as pd
sys.path[:0] = ["src", "."]
from tests.canonical.replay_committed import relabel, POLICY_LABELS, _read
from pathlib import Path
for name in ["properties.csv", "property-replicates.csv.gz", "performance-tests.csv", "equivalence.csv"]:
    path = Path("tests/canonical/lmtp_shift") / name
    shown = subprocess.run(["git", "show", f"origin/main:{path.as_posix()}"], capture_output=True).stdout
    before = relabel(_read(shown, name), POLICY_LABELS); after = _read(path, name)
    for c in after.columns:
        l, r = before[c], after[c]
        if pd.api.types.is_numeric_dtype(l) and pd.api.types.is_numeric_dtype(r):
            a, b = l.to_numpy(float), r.to_numpy(float)
            d = ~((a == b) | (np.isnan(a) & np.isnan(b)))
            if d.any():
                rel = np.abs(a[d]-b[d]) / np.maximum(np.abs(a[d]), np.abs(b[d]))
                print(name, c, d.sum(), "max rel", rel.max(), "max abs", np.abs(a[d]-b[d]).max())
        else:
            d = (l.astype(str) != r.astype(str)).to_numpy()
            if d.any():
                print(name, c, d.sum(), "TEXT", repr(l[d].iloc[0])[:120], "->", repr(r[d].iloc[0])[:120])
