"""X182 p19 part 2: reference_df of every T59/G67 row's cells, from the committed replicate fits."""
import sys, csv
sys.path.insert(0, ".")
import pandas as pd
from cleverly._support_rows import LONGITUDINAL_ROWS, POINT_ROWS
SUPPORT_ROWS = (*POINT_ROWS, *LONGITUDINAL_ROWS)
reps = {d: pd.read_parquet(f"tests/canonical/{d}/property-replicates.parquet")
        for d in ("replicate_weight_tmle", "replicate_weight_ltmle")}
w = csv.writer(sys.stdout)
w.writerow(["row", "cell", "fits", "withheld", "reference_df_of_fits_with_interval"])
for row in SUPPORT_ROWS:
    if not (row.id.startswith("T59.") or row.id.startswith("G67.")): continue
    d = "replicate_weight_tmle" if row.id.startswith("T59") else "replicate_weight_ltmle"
    for cell in row.cells:
        c = cell.split("/", 1)[1]
        s = reps[d][reps[d].cell == c]
        ok = s[s.std_error.notna()]
        vals = sorted(set(round(v, 3) for v in ok.reference_df))
        w.writerow([row.id, c, len(s), int(s.withheld.sum()), ";".join(map(str, vals)) if len(vals) < 4 else f"{min(vals)}..{max(vals)} ({len(vals)} values)"])
