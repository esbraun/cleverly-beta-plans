"""Build the X160 scale table from harness records: `python table.py <dir> [<dir> ...]`.

`python -m harness table` leaves wall, learner and overhead blank for the X160 routes, so this
reads each `<cell>/record.json` directly (fields `cold`, `stages.plan`, `stage_peaks`,
`planned`, `counted_fits`). Each argument is a directory of cell directories.
"""
import json
import sys
from pathlib import Path


def fmt(x, nd=1):
    return "-" if x is None else f"{x:.{nd}f}"


rows = []
for root in sys.argv[1:]:
    for rec in sorted(Path(root).glob("*/record.json")):
        r = json.loads(rec.read_text())
        cold = r.get("cold") or {}
        planned = (r.get("planned") or {}).get("total_fits")
        rows.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} / {} |".format(
            rec.parent.name, r["status"], fmt(r["design_bytes"] / 1e9, 3),
            fmt((r.get("stages") or {}).get("plan")), fmt(cold.get("wall")),
            fmt(cold.get("learner_seconds_union")), fmt(cold.get("overhead")),
            fmt(r["peak_rss"] / 1e9, 2), fmt(cold.get("peak_above_data_in_designs"), 2),
            "-" if planned is None else planned, r.get("counted_fits")))
print("| cell | status | design GB | plan s | fit wall s | learner s (union) | overhead s | peak RSS GB "
      "| peak above data (designs) | planned / counted |")
print("|---|---|---|---|---|---|---|---|---|---|")
print("\n".join(rows))
