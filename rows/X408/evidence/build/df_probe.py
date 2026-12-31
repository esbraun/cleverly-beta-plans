"""Show the documented df limit and absent diagnostic endpoints on a dev row."""

import json
import sys
from pathlib import Path

row = json.loads((Path(sys.argv[1]) / "hazard-0-main1.jsonl").open().readline())
assert row["index"] == 0
e = row["any"]["functions"]["T"]["on"]
print("development seed 408999 index 0, any-event T", e["status"])
print(e["dfs"])
for key in ("psi", "plugin_std_err", "plugin_interval_lower", "plugin_interval_upper"):
    print(key, e["display"][key])
