"""Run one set of the screen, one JSON line per attempt, resuming after a stop.

python run.py OUT J LAW first|confirm     the checkout of cleverly-tmle is first on PYTHONPATH
python run.py OUT read                    print the reading of every complete set
"""

import json
import sys
from pathlib import Path

from tests.studies import policy_difference_interval as screen

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)


def load(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.endswith("}")]


if sys.argv[2] == "read":
    for path in sorted(out.glob("*.jsonl")):
        j, law, stage = path.stem.split("-")
        records = load(path)
        need = 1000 if stage == "first" else 3000
        if len(records) < need:
            print(path.stem, "incomplete", len(records), "of", need)
            continue
        report = screen.evaluate(records, confirmation=stage == "confirm")
        for key, item in report.items():
            print(json.dumps({"set": path.stem, "comparison": key, **item}, default=float))
        errors = [x["error"] for x in records if x["error"]]
        if errors:
            print(path.stem, "errors", len(errors), sorted(set(errors))[:3])
else:
    j, law, stage = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    path = out / f"{j}-{law}-{stage}.jsonl"
    done = {x["i"] for x in load(path)} if path.exists() else set()
    if path.exists():  # drop a line cut off by a stop
        path.write_text("".join(json.dumps(x) + "\n" for x in load(path)))
    with path.open("a") as file:
        for i in range(1000) if stage == "first" else range(1000, 4000):
            if i not in done:
                file.write(json.dumps(screen.attempt(i, j, law), default=float) + "\n")
                file.flush()
