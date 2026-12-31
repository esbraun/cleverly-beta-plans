"""From scratch, reconcile verbose pytest outcomes with the changed-file collection."""
from collections import Counter
from pathlib import Path
import re

root = Path(__file__).resolve().parent


def lines(name):
    return (root / (name + ".log")).read_text(encoding="utf8").splitlines()


expected = {s for s in lines("collect") if s.startswith("tests/unit/") and "::" in s}
results = {}
source = {}
for batch in [*(f"part{i}" for i in range(9)), "tail4", "tail6", "tilt01", "tilt02"]:
    data = lines(batch)
    assert data[0] == "verified tmle"
    for s in data:
        match = re.match(r"^(tests/unit/.*?::.+) (PASSED|FAILED|ERROR|XFAIL|SKIPPED) ", s)
        if match:
            node, result = match.groups()
            assert node in expected, node
            if node in results:
                assert "seeds_are_unused" in node and result == "PASSED"
            results[node] = result
            source[node] = batch
    print(batch, data[-1].strip("= ") if batch not in ("part4", "part6") else
          str(sum(" PASSED " in s for s in data)) + " passed before stop")
print("collected", len(expected), "accounted", len(results), Counter(results.values()))
for name in sorted({s.split("::")[0] for s in expected}):
    print(name, dict(Counter(results.get(s, "memory") for s in expected if s.startswith(name + "::"))))
for node in sorted(expected):
    if results.get(node) != "PASSED":
        print(results.get(node, "memory"), node)
for name in ("static", "tutorial01", "lint", "format"):
    print(name, lines(name)[-1])
with (root / "cases.tsv").open("w", encoding="utf8", newline="\n") as out:
    print("batch", "result", "node", sep="\t", file=out)
    for node in sorted(expected):
        print(source.get(node, "pilot02" if "msm_cumulative" in node else "comp02"),
              results.get(node, "memory"), node, sep="\t", file=out)
