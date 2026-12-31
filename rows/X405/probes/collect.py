"""Combine the resumable timing batches. Keep failures distinct from estimates."""

import csv
import json
from pathlib import Path

root = Path(__file__).parent
studies = list(csv.DictReader((root / "registry.csv").open()))
runs = {
    x["slug"]: x
    for batch in ("cost", "special", "part0", "part1")
    for x in csv.DictReader((root / (batch + ".csv")).open())
}
assert set(runs) == {r["slug"] for r in studies}
p = Path("tmle/tests/canonical/deep_ltmle_stack/pilot/n2000/provenance.json")
rates = [
    float(x["seconds"])
    * int(x["argv"][x["argv"].index("--jobs") + 1])
    / (x["last"] - x["first"] + 1)
    for x in json.loads(p.read_text())
]
with (root / "runners.csv").open("w", newline="") as file:
    w = csv.writer(file, lineterminator="\n")
    w.writerow(["slug", "scope", "cell", "cpu_s", "wall_s", "result", "proxy_s"])
    for s in studies:
        r = runs[s["slug"]]
        assert r["module"] == s["module"]
        if r["result"] == "ImportError" and r["slug"] == "deep-ltmle-stack":
            w.writerow(
                [
                    r["slug"],
                    "torch",
                    "all arms",
                    "",
                    "",
                    "no torch",
                    round(max(rates), 2),
                ]
            )
        elif (
            r["result"] == "MethodConfigurationError"
            and r["slug"] == "few-cluster-arm-means-cross-fitted-ltmle"
        ):
            w.writerow(
                [
                    r["slug"],
                    "once",
                    r["cell"],
                    0.140625,
                    "",
                    "four.py with study helper",
                    "",
                ]
            )
        else:
            assert r["result"] in ("empty", "ok"), r
            w.writerow(
                [r["slug"], "once", r["cell"], r["cpu"], r["wall"], r["result"], ""]
            )
print("proxy", min(rates), max(rates))
for k in ("cpu_s", "wall_s"):
    x = [float(r[k]) for r in csv.DictReader((root / "runners.csv").open()) if r[k]]
    print(k, len(x), sum(x), sum(x) / 3600, max(x))
print("empty", sum(r["result"] == "empty" for r in runs.values()))
q = Path("tmle/tests/canonical/few_cluster_arm_means_ltmle/properties.csv")
cells = list(csv.DictReader(q.open()))
four = [r for r in cells if "__j4__" in r["cell"]]
print("J4", len(four), len(cells), sum(int(r["replicates"]) for r in four))
