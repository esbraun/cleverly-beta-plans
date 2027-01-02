import json
from pathlib import Path


def read(name):
    return {
        k: fields
        for k, *fields in map(
            json.loads, Path(__file__).with_name(name + ".jsonl").read_text().splitlines()
        )
    }


a, b = map(read, ("base", "build"))
assert a.keys() == b.keys() and len(a) == 97
unchanged = [k for k in a if k.split()[-1] not in ("copies", "far", "trim")]
for k in unchanged:
    if a[k] != b[k]:
        print("difference", k, [x == y for x, y in zip(a[k], b[k])])
assert all(a[k] == b[k] for k in unchanged)
print("identical", len(unchanged), "of", len(a), "including warnings")


def gap(x, y, ref):
    return max(abs(i[0] - j[0]) / r[1] for i, j, r in zip(x[-1], y[-1], ref[-1], strict=True))


for route in ("TMLE", "LTMLE", "SDR"):
    for case in ("copies", "far", "trim"):
        moves = []
        residual = []
        for seed in range(4):
            key = f"{route} {seed} "
            ref = a[key + ("deleted" if case == "trim" else "positive")]
            k = key + case
            moves.append(gap(a[k], b[k], ref))
            residual.append(gap(b[k], ref, ref))
        print(
            route,
            case,
            "BASE to build in deletion SE",
            min(moves),
            max(moves),
            "max deletion gap",
            max(residual),
        )
