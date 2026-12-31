"""Run from workspace root with env/Scripts/python.exe probe.py [pilot|short|full].
One process per worktree, independent of the editable install. No study writer.
"""

from pathlib import Path
import os, sys, time, json, subprocess, hashlib, math

here = Path(__file__).resolve().parent
root = here.parents[4]
scratch = root / "scratch"
mode = sys.argv[1]
limit = {"pilot": 1, "short": 20, "full": 200}[mode]


def worker(tree):
    import cleverly
    import numpy as np
    import pandas as pd
    from tests.studies import (
        projection_methods as pm,
        projection_methods_properties as prop,
    )
    from tests.studies import few_cluster_point_estimands as fc

    assert Path(cleverly.__file__).resolve() == root / tree / "src/cleverly/__init__.py"
    print(tree, "src/cleverly/__init__.py", flush=True)
    groups = {g.label: g for g in pm.GROUPS if g.method == "drtmle"}
    few = {k: fc.declared_estimands(*k) for k in fc.grid() if k[0] == "drtmle_known"}
    table = fc.declared_cells()
    assert sum(map(len, few.values())) == (table.fit == "drtmle_known").sum()
    cells = {g.label: sorted(g.name(t) for t in g.terms) for g in groups.values()}
    for k, names in few.items():
        assert names
        cells["/".join(map(str, k))] = sorted(names)
    manifest = here / "cells.json"
    if tree == "base":
        if manifest.exists():
            assert cells == json.loads(manifest.read_text())
        else:
            manifest.write_text(json.dumps(cells, indent=1) + "\n", newline="\n")
    else:
        while not manifest.exists():
            time.sleep(0.2)
        assert cells == json.loads(manifest.read_text())

    def draw(key, i):
        if key in groups:
            g = groups[key]
            f, _ = pm.draw_from_seed(key, g.n, prop.sample_seed(key, i))
            return f, pm.fit(g, f, prop.fold_seed(key, i))
        fit, opt, name, j = key.split("/")
        j = int(j)
        f = fc.draw(name, j, opt, fc.draw_seed(name, opt, j, i, "property"))
        f, _ = fc.positivity_frame((name, opt, j), i, "property", f)
        return f, fc.fit_result(fit, opt, name, f, j * fc.OPTIONS[opt].clusters)

    def measure(e):
        shown = bool(e.supplies_inference)
        values = dict(point=float(e.psi), plugin=float(e.plugin_std_error))
        if shown:
            values.update(
                reported=float(e.std_error), lower=float(e.ci[0]), upper=float(e.ci[1])
            )
        assert all(math.isfinite(v) for v in values.values())
        return [shown, str(e.support.label), str(e.inference), values]

    def read(key, i):
        f, r = draw(key, i)
        assert set(cells[key]) <= set(r.estimates), (key, cells[key], list(r.estimates))
        exits = {}
        for name, x in r.fluctuations.items():
            red = getattr(x, "reduction", None)
            exits[str(name)] = [
                bool(x.converged),
                str(x.failure),
                None if red is None else str(red.exit_reason),
            ]
        assert exits
        digest = hashlib.sha256(
            pd.util.hash_pandas_object(f).values.tobytes()
        ).hexdigest()
        return [key, i, digest, exits, {k: measure(e) for k, e in r.estimates.items()}]

    with (scratch / f"{tree}-{mode}.jsonl").open("w", newline="\n") as file:
        for key in cells:
            start = time.perf_counter()
            count = min(20, limit) if key in groups and groups[key].n > 4000 else limit
            for i in range(count):
                try:
                    row = read(key, i)
                except Exception as e:
                    print(
                        key,
                        i,
                        type(e).__name__,
                        str(e)[:250],
                        file=sys.stderr,
                        flush=True,
                    )
                    row = [key, i, None, None, {}]
                file.write(json.dumps(row, allow_nan=False) + "\n")
            file.flush()
            print(key, count, round(time.perf_counter() - start, 4), flush=True)


def compare(a, b):
    assert a[2] and a[3] and a[4]
    assert a[:4] == b[:4] and a[4].keys() == b[4].keys()
    peak = 0.0
    for name, record in a[4].items():
        other = b[4][name]
        assert record[:3] == other[:3] and record[3].keys() == other[3].keys()
        for k, value in record[3].items():
            size = record[3].get("reported", record[3]["plugin"])
            d = abs(value - other[3][k]) / (size or 1.0)
            assert d <= 1e-6, (a[:2], name, k, d)
            peak = max(d, peak)
    return peak


def summary():
    from copy import deepcopy

    cells = json.loads((here / "cells.json").read_text())
    peaks = {}
    expected = {
        (k, i)
        for k in cells
        for i in range(min(limit, 20) if k in ("dr_slow_16k", "dr_slow_64k") else limit)
    }
    total = len(expected)
    shown = 0
    count = 0
    with (
        (scratch / f"base-{mode}.jsonl").open() as a,
        (scratch / f"tmle-{mode}.jsonl").open() as b,
    ):
        for x, y in zip(a, b, strict=True):
            row, other = map(json.loads, (x, y))
            key, i = row[:2]
            expected.remove((key, i))
            assert set(cells[key]) <= set(row[4])
            peaks[key] = max(peaks.get(key, 0), compare(row, other))
            count += len(row[4])
            shown += sum(e[0] for e in row[4].values())
            if count == len(row[4]):
                name = next(iter(row[4]))
                for field in ("point", "reported", "plugin"):
                    mutated = deepcopy(row)
                    v = mutated[4][name][3]
                    v[field] += 1e-4 * v["reported"] if field == "point" else v[field]
                    try:
                        compare(row, mutated)
                    except AssertionError:
                        print(field, "control rejected")
                    else:
                        raise AssertionError(field)
    assert not expected
    projected = []
    for tree in ("base", "tmle"):
        times = {}
        for line in (scratch / f"{tree}-{mode}.txt").read_text().splitlines()[1:]:
            key, n, t = line.split()
            times[key] = float(t)
        assert times.keys() == cells.keys()
        projected.append(
            sum(
                v
                * (
                    min(20, 200) / min(20, limit)
                    if k in ("dr_slow_16k", "dr_slow_64k")
                    else 200 / limit
                )
                for k, v in times.items()
            )
        )
        print(
            tree,
            round(sum(times.values()), 2),
            "s",
            round(projected[-1], 1),
            "s projected",
        )
    print("projected two-process wall hours", round(max(projected) / 3600, 3))
    print(
        "groups",
        len(cells),
        "cells",
        sum(map(len, cells.values())),
        "paired draws",
        total,
        "estimates",
        count,
        "shown",
        shown,
        "max",
        max(peaks.values()),
    )
    (here / f"peaks-{mode}.json").write_text(
        json.dumps(peaks, indent=1) + "\n", newline="\n"
    )


if __name__ == "__main__":
    if len(sys.argv) > 2:
        worker(sys.argv[2])
    else:
        tasks = []
        for tree in ("base", "tmle"):
            env = dict(
                os.environ,
                PYTHONPATH=os.pathsep.join(
                    map(str, [root / tree / "src", root / tree])
                ),
                PYTHONDONTWRITEBYTECODE="1",
                OPENBLAS_NUM_THREADS="1",
                OMP_NUM_THREADS="1",
                MKL_NUM_THREADS="1",
            )
            with (scratch / f"{tree}-{mode}.txt").open("w") as f:
                tasks.append(
                    subprocess.Popen(
                        [sys.executable, "-u", __file__, mode, tree], env=env, stdout=f
                    )
                )
        assert [p.wait() for p in tasks] == [0, 0]
        summary()
