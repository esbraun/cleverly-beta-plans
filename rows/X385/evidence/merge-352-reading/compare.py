import json
from collections import Counter
from pathlib import Path


def load(tree):
    lines = Path(f"scratch/{tree}.jsonl").read_text().splitlines()
    assert len(lines) == 42
    controls = Path(f"scratch/{tree}.control").read_text().splitlines()
    assert len(controls) == 9
    return dict(map(json.loads, lines + controls))


merge = load("tmle")
first = load("x385")
for tree in ["main", "x385"]:
    other = load(tree)
    assert other.keys() == merge.keys()
    counts = Counter()
    for case, rows in merge.items():
        assert rows.keys() == other[case].keys()
        delta = [k for k, v in rows.items() if v[:6] != other[case][k][:6]]
        route = case.split("-")[0]
        active385 = route in ("rule", "coin", "long") and "-10-" in case
        active352 = route in ("natural", "missing", "rare", "rule", "coin", "long")
        if not (active385 if tree == "main" else active352):
            reasons = [k for k, v in rows.items() if v[-1] != other[case][k][-1]]
            if reasons:
                print("support reason changed", tree, case, reasons)
            counts["reason_changes"] += len(reasons)
            assert not delta, (tree, case, delta)
            counts["inactive"] += 1
            counts["inactive_rows"] += len(rows)
        if active385 and "-1-" in case:
            for name in ("d0", "d1"):
                assert rows[name][5] > 0 and rows[name][6] and not rows[name][7]
                assert rows[name][:6] == first[case][name][:6]
        counts["fits"] += not delta
        counts["rows"] += len(rows) - len(delta)
        counts["all"] += len(rows)
        print(tree, case, "changed", ",".join(delta) or "-")
    print(tree, dict(counts))
