"""One row per cell from the draws in a folder: ``python summarize.py <folder>`` writes summary.csv here."""
import collections, os, re, sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import run_copy

cells = collections.defaultdict(list)
for path in sorted(Path(sys.argv[1]).glob("*.csv")):
    cells[re.sub(r"_\d+$", "", path.stem)].append(pd.read_csv(path))
rows = []
for name, parts in cells.items():
    frame = pd.concat(parts, ignore_index=True)
    run_copy.FORMS = tuple(form for form in ("exact", "exactg", "kept") if form in frame)
    # pandas reads a bare "null" back as missing
    rows.append(run_copy.summary(frame, "null_v10" if name == "null" else name))
pd.DataFrame(rows).round(4).to_csv(Path(__file__).with_name("summary.csv"), index=False)
