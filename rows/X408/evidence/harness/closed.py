"""Part A. Compare observed first-event changes with shipped signed leaves."""

import sys
from collections import Counter
from itertools import product
from pathlib import Path as FilePath

from schedule import HERE, ROOT, SIZES, a_seed, check_env, settings, write

check_env()
import cleverly
import numpy as np
from cleverly.inference._incidence import Leaf, Path, withhold

sys.path.append(str(HERE.parent))
import pilot

assert np.__version__ == "2.5.5"
assert (ROOT / "tmle/src").resolve() in FilePath(cleverly.__file__).resolve().parents

KEYS = (
    "T2",
    "P2",
    "P2-Q2",
    "T2-T1",
    "d:P2",
    "d:T2-T1",
    "rmst3",
    "d:T2",
    "d:rmst3",
    "1,.9",
)
SCORES = {
    "T2": (1, 1, 1, 1, 0),
    "P2": (1, 0, 1, 0, 0),
    "P2-Q2": (1, -1, 1, -1, 0),
    "T2-T1": (0, 0, 1, 1, 0),
    "rmst3": (2, 2, 1, 1, 0),
    "1,.9": (10, 9, 10, 9, 0),
}


def truth(x, y, key):
    terms = SCORES[key.removeprefix("d:")]
    gap = 0
    totals = {0}
    for states, sign in [(x, 1)] + ([(y, -1)] if key.startswith("d:") else []):
        vals = {sign * terms[i] for i in states}
        if 4 not in states and min(vals) * max(vals) > 0:
            gap = max(gap, min(map(abs, vals)))
        totals = {u + v for u, v in product(totals, vals)}
    return not any(a - b >= gap for a, b in product(totals, repeat=2))


def oracle(rows):
    w, a, _, t, I = rows
    # Independent table by WA, event time and final cause.
    kind = np.where(t == 3, 4, 2 * (t - 1) + (I[:, 1] == 0))
    counts = np.bincount(5 * (2 * w + a) + kind, minlength=20).reshape(4, 5)
    x, y = counts[0] + counts[3], counts[0] + counts[2]
    missing = [k for k in (0, 3, 2) if not counts[k].sum()]
    if not x[2:].sum():
        missing.append(4)
    if not y[2:].sum():
        missing.append(5)
    return set(np.flatnonzero(x)), set(np.flatnonzero(y)), missing


def records(rows):
    _, a, f, t, I = rows
    result = []
    for label, mask in (("rule", f), ("ctl", a == 0)):
        seen = tuple(
            (cause, h)
            for j, cause in enumerate("PQ")
            for h in (1, 2)
            if np.any(mask & (t == h) & (I[:, 2 * j + h - 1] == 1))
        )
        survivor = bool(np.any(mask & (t > 2)))
        result.append(
            Path(
                label, 2, seen, survivor, bool(np.any(mask & (t == 2)) and not survivor)
            )
        )
    return result


def shipped(paths, key):
    b = pilot.FUN[key.removeprefix("d:")]
    leaves = tuple(
        Leaf(p, "PQ"[j // 2], j % 2 + 1, v * s)
        for p, s in zip(paths, (1, -1))
        if s > 0 or key.startswith("d:")
        for j, v in enumerate(b)
        if v
    )
    return withhold(leaves, False)


def exhaust():
    rows = []
    for a, b in product(range(1, 16), range(1, 32)):
        if not a & 12 or not b & 28:
            continue
        sets = [{i for i in range(5) if n >> i & 1} for n in (a, b)]
        paths = [
            Path(
                k,
                2,
                tuple(("PQ"[j % 2], 1 + j // 2) for j in s if j < 4),
                4 in s,
                4 not in s,
            )
            for s, k in zip(sets, ("rule", "ctl"))
        ]
        values = [int(truth(*sets, key)) for key in KEYS]
        assert values == [int(shipped(paths, key)) for key in KEYS]
        rows.append([a, b, *values])
    assert len(rows) == 336
    return rows


def cell(mode, n, h, r, m):
    d = m / (n / 2 * (1 - h))
    seed = a_seed(mode, n, h, r, m)
    g = np.random.default_rng(seed)
    target = 4 if mode == "dev" else 2000
    count = Counter(accepted=0, attempts=0, survivor=0, empty=0)
    coverage = Counter()
    losses = {k: [0, 0] for k in KEYS}
    direction = {k: [0, 0] for k in KEYS}
    perfect = {k: [0, 0] for k in KEYS}
    while count["accepted"] < target:
        count["attempts"] += 1
        rows = pilot.cell(g, n, h, d, r)
        x, y, missing = oracle(rows)
        if missing:
            count["empty"] += 1
            count.update("missing_" + str(v) for v in missing)
            continue
        if 4 in x:
            count["survivor"] += 1
            continue
        paths = records(rows)
        assert paths[0].full
        # Reuse precisely this attempt. No advance of the draw stream in pilot.one.
        original = pilot.cell
        try:
            pilot.cell = lambda *args: rows
            stats = pilot.one(None, n, h, d, r)
        finally:
            pilot.cell = original
        assert stats is not None and len(stats) == 2 * len(pilot.FUN)
        for k, (hit, se) in stats.items():
            assert np.isfinite(se) and isinstance(hit, (bool, np.bool_))
            coverage[k] += int(hit)
        for k in KEYS:
            decision = shipped(paths, k)
            assert decision == truth(x, y, k), (seed, count, k, x, y)
            if k == "T2":
                assert decision
            covered = int(stats[k][0])
            if decision:
                losses[k][covered] += 1
            # Descriptive only. X350 checked a strict direction or all zero
            # among seen pairs with a nonzero possible failure elsewhere.
            scores = SCORES[k.removeprefix("d:")]
            for states in [x, y] if k.startswith("d:") else [x]:
                vals = [scores[i] for i in states]
                if 4 not in states and (
                    min(vals) > 0 or max(vals) < 0 or not any(vals)
                ):
                    direction[k][covered] += 1
                    break
            if not covered:
                perfect[k][covered] += 1
        count["accepted"] += 1
    assert count["attempts"] == target + count["empty"] + count["survivor"]
    return dict(
        seed=seed,
        counts=count,
        coverage=coverage,
        losses=losses,
        direction=direction,
        oracle=perfect,
        comparisons=6 * target,
        discrepancies=0,
    )


if __name__ == "__main__":
    mode, size, directory = sys.argv[1:]
    hashes = settings(mode)
    n = int(size)
    assert n in SIZES
    print("tmle/src/cleverly", cleverly.__version__, n, flush=True)
    import psutil

    import csv

    with (HERE / "supports.csv").open(newline="") as file:
        table = csv.reader(file)
        assert next(table) == ["rule", "control", *KEYS]
        assert exhaust() == [list(map(int, row)) for row in table]
    cells = [
        cell(mode, n, h, r, m) for h, r, m in product((0.2, 0.7), (0.5, 0.1), (1, 3))
    ]
    write(FilePath(directory) / f"A-{n}.json", dict(hashes=hashes, cells=cells))
    peak = getattr(psutil.Process().memory_info(), "peak_wset", None)
    if peak is None:
        import resource

        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
            1 if sys.platform == "darwin" else 1024
        )
    print(
        sum(x["comparisons"] for x in cells),
        "comparisons, zero discrepancies, peak bytes",
        peak,
    )
