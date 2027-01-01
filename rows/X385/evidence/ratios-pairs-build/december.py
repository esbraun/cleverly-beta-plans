"""Compare the registered candidate digests without sampling."""

from pathlib import Path
from collections import Counter

here = Path(__file__).resolve().parent.parent


def table(name):
    rows = [
        line.split()
        for line in (here / "contrasts-build" / (name + ".tsv"))
        .read_text()
        .splitlines()
    ]
    result = {key: (digest, int(hit)) for key, digest, hit in rows}
    assert len(rows) == len(result)
    return result


off, old, check = map(table, ("off", "now", "verify"))
assert old == check and old.keys() == off.keys()
print(len(old), "keys, December equals verification")
for cell in sorted({x.split("/")[0] for x in old}):
    subset = [v for k, v in old.items() if k.startswith(cell + "/")]
    print(
        cell,
        len(subset),
        dict(
            Counter(
                "lost" if d == "lost" else "covered" if c else "miss" for d, c in subset
            )
        ),
    )
print("Changes from disabled to December")
for k in old:
    if off[k] != old[k]:
        print(k, off[k], old[k])
for cell in "empty_shared natural two_ways early_event two_parts shared_event".split():
    rows = [
        line.split(",")
        for line in (here / "ratios" / (cell + ".csv")).read_text().splitlines()
    ]
    assert sorted(int(r[0]) for r in rows) == list(range(len(rows)))
    print(
        cell, len(rows), "old hit keys needing refit", sum(int(r[1]) != 0 for r in rows)
    )
