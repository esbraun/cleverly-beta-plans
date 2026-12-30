"""Resume a range of a pilot in a separate scratch directory. Merge only after all writers stop."""

from pilot import run, mtp, sys, cache, out, pd, json, np
import pilot
from pathlib import Path

label = sys.argv[1]


def merge():
    data = {}
    for path in [cache / (label + ".ndjson"), *cache.glob("part-*/" + label + ".ndjson")]:
        if not path.exists():
            continue
        with path.open() as f:
            for line in f:
                if not line.endswith("\n"):
                    continue
                x = json.loads(line)
                i = x[0]["rep"]
                if i in data:
                    for row, prev in zip(x, data[i], strict=True):
                        assert (
                            row["seed"] == prev["seed"]
                            and abs(row["estimate"] - prev["estimate"]) < 1e-10
                        )
                data[i] = x
    print(label, len(data), flush=True)
    if set(data) == set(range(1000)):
        df = pd.DataFrame([r for i in range(1000) for r in data[i]])
        assert df.seed.nunique() == 1000
        df.to_parquet(out / (label + ".parquet"), index=False)


if len(sys.argv) == 2:
    merge()
else:
    lo, hi = map(int, sys.argv[2:])
    pilot.cache = pilot.out = cache / f"part-{lo}-{hi}"
    pilot.cache.mkdir(exist_ok=True)
    pilot.range = lambda count: range(lo, count)
    run(label, mtp, hi)
