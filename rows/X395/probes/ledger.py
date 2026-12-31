"""Summarize checkpoints, retaining one-key time estimates for unrun groups."""

import csv, json
from collections import defaultdict
from pathlib import Path

home = Path(__file__).parent
inventory = list(csv.DictReader((home / "inventory2.csv").open()))
remaining = defaultdict(float)
done = defaultdict(int)
cost = defaultdict(float)
reads = defaultdict(int)
eligible = defaultdict(int)
switched = defaultdict(int)
for path in home.glob("refit*.jsonl"):
    i = abs(int(path.stem[5:]))
    for line in path.read_text().splitlines():
        b = json.loads(line)
        done[i, b["group"]] += b["n"]
        cost[i] += b["cpu"] / 3600
        reads[i] += b["reads"]
        eligible[i] += b["eligible"]
        switched[i] += b["on"]
for line in (home / "timing.txt").read_text().splitlines():
    i, g, n, r, t, h = line.split()
    i = int(i)
    assert done[i, g] <= int(n)
    remaining[i] += (int(n) - done[i, g]) * float(t) / 3600
with (home / "ledger.txt").open("w", newline="") as f:
    print("id study primary properties keys reads eligible switched cpu_h remaining_h", file=f)
    for row in sorted(inventory, key=lambda row: -int(row["primary"]) - int(row["properties"])):
        i = int(row["id"])
        print(
            *row.values(),
            sum(v for (j, g), v in done.items() if j == i),
            reads[i],
            eligible[i],
            switched[i],
            round(cost[i], 4),
            round(remaining[i], 3),
            file=f,
        )
    print(
        "total",
        sum(done.values()),
        sum(reads.values()),
        sum(eligible.values()),
        sum(switched.values()),
        round(sum(cost.values()), 4),
        round(sum(remaining.values()), 3),
        file=f,
    )
