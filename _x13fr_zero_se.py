from pathlib import Path
import pandas as pd
root = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13/tests/canonical")
files = sorted(list(root.glob("*/replicates.csv.gz")) + list(root.glob("*/property-replicates.csv.gz")))
total = 0; hits = 0; nocol = []
for f in files:
    frame = pd.read_csv(f, float_precision="round_trip", low_memory=False)
    cols = [c for c in frame.columns if "std_err" in c or c in ("se", "std_error")]
    if not cols:
        nocol.append(f.parent.name + "/" + f.name); continue
    for c in cols:
        v = pd.to_numeric(frame[c], errors="coerce")
        z = int((v == 0).sum()); total += int(v.notna().sum()); hits += z
        if z: print("ZERO", f.parent.name, f.name, c, z)
print(len(files), "files;", total, "SE values;", hits, "zeros; files without an SE column:", nocol)
