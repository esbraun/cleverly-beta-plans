"""Produce a small, auditable index of all retained attempts and completed rows."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
records = []
for path in sorted(root.glob("*.jsonl")):
    if path.name == "runs.jsonl":
        continue
    for line in path.read_text().splitlines():
        row = json.loads(line)
        if row.get("status") == "started":
            continue
        row["raw_file"] = path.name
        records.append(row)
(root/"summary.json").write_text(json.dumps({"source_commit":"619ce112172e11698c4774d752b4f627cad3ffda", "attempts":[json.loads(line) for line in (root/"runs.jsonl").read_text().splitlines()], "operation_and_fixture_records":records},indent=2)+"\n")
