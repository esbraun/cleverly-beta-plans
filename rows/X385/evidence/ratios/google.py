"""One task per process. Paths are relative to this file. Save each part separately."""

from screens import *
from events import D, names as bn, fresh
from stress import stress
from audit import audit, report
from dataclasses import replace
import csv, ast


def bkey(c, j):
    law = D.CELLS[c]
    try:
        rows = D.key_records(
            law, D.draw(law, np.random.default_rng(D.seed_of("x353-run", c, j)))
        )
    except Exception as exc:
        if type(exc).__name__ != "LongitudinalError":
            raise
        return [-1, 0, 0, 0]
    return [
        sum(r["status_moved"] for r in rows if r["arm"] == "rule"),
        *[
            int(r["status"] == D.CONSTANT_NODE_STATUS)
            for r in rows
            if r["arm"] == "rule"
        ],
    ]


def mean(thin, j):
    rng = np.random.default_rng([27010132, thin, j])
    cell = replace(
        D.CELLS["light"], treated=(0.4, 0.4), share=(0.3, 0.3), hazard=D._flat(0.2, 0.2)
    )
    if thin and rng.random() < 0.5:
        cell = D.CELLS["light"]
    f = D.draw(cell, rng)
    try:
        r = D.fit(cell, f)
    except Exception as exc:
        return [0, type(exc).__name__, 0, 0, 0, np.nan, np.nan]
    a = r.estimates[D.level_name(3)]
    p = a._before_level or a
    fit = r.fits["stay @ t=3"]
    hit = bool(fit._level_hits)
    paid, units = D.added_variance(cell, f, fit, "rule")
    ok = p.supplies_inference
    if ok:
        assert np.isclose(
            p.node.node_variance if p.node else 0.0, paid, rtol=1e-7, atol=1e-14
        )
    # Diagnostic of the broad, level-disabled reading only.
    counts = []
    same = np.ones(len(f), bool)
    for h in D.HORIZONS:
        same &= f.A1 == f[f"A{h}"]
        for v in [0, 1]:
            y = f.loc[same & (f.A1 == v), f"Y{h}"].dropna()
            counts.append(min(y.sum(), len(y) - y.sum()))
    clean = ok and not hit and not units and min(counts) >= 10
    t = D.truth(cell, 3)
    logit = lambda x: np.log(x / (1 - x))
    return [
        int(hit),
        p.inference,
        int(ok),
        int(clean),
        int(ok and p.ci[0] <= t <= p.ci[1]),
        logit(p.psi) - logit(t) if ok else np.nan,
        p.std_error / (p.psi * (1 - p.psi)) if ok else np.nan,
    ]


jobs = {
    c: (2696 if c == "shared_event" else 5, 4000, lambda j, c=c: registered(c, j))
    for c in ["shared_event", "shared_rare", "empty_side", "hidden_side", "regimens"]
}
for c in bn:
    jobs["b_" + c] = (2, D.CELLS[c].replicates, lambda j, c=c: bkey(c, j))
for route in routes + ["mean"]:
    for thin in (0, 1):
        jobs[route + str(thin)] = (
            0,
            1000,
            lambda j, r=route, t=thin: mean(t, j) if r == "mean" else draw(r, t, j),
        )
for c in ["unequal", "swapped"]:
    jobs["more_" + c] = (100, 1000, lambda j, c=c: fresh(c, j))
for n in [2400, 18000]:
    jobs["hot" + str(n)] = (12, 1000, lambda j, n=n: stress(n, j))


def tasks():
    for key, (start, stop, fn) in jobs.items():
        for lo in range(start, stop, 100):
            yield key, lo, min(lo + 100, stop), fn, root / f"part-{key}-{lo}.csv"


def work(key, offset):
    _, lo, hi, fn, path = next(t for t in tasks() if t[:2] == (key, offset))
    if path.exists():
        data = path.read_bytes()
        if not data.endswith(b"\n"):
            data = data[: data.rfind(b"\n") + 1]
            path.write_bytes(data)
        for row in csv.reader(data.decode().splitlines()):
            assert int(row[0]) == lo < hi
            lo += 1
    with path.open("a", newline="\n") as f:
        for j in range(lo, hi):
            values = fn(j)
            print(j, *values, sep=",", file=f, flush=True)


def collect(key):
    a = pd.concat(
        [pd.read_csv(path, header=None) for k, _, _, _, path in tasks() if k == key]
    )
    assert list(a[0]) == list(range(*jobs[key][:2]))
    return a.set_index(0)


def bgates():
    import tests.studies.canonical_thin_node_supplement as M
    import tests.studies.thin_node_supplement_properties as P

    assert M.STREAM == "x353-run"
    rows = P.fit_records(
        pd.read_parquet(M.STUDY.artifacts / "property-replicates.parquet")
    )
    saved = {
        line.split()[0]: dict(ast.literal_eval(line.split(" ", 1)[1]))
        for line in (root / "repro-b.txt").read_text().splitlines()
    }
    for c in bn:
        h = D.CELLS[c].horizon
        a = rows[rows.cell == c].copy()
        m = collect("b_" + c)
        missing = set(range(len(m) + 2)) - set(a.replicate)
        assert missing == set(m.index[m[1] == -1]) and not a.status_moved.any()
        m = m[m[1] != -1]
        print(c, "before", D.gate_table(a).to_string(index=False))
        # Only coverage, gain and controls read coverage at h. Width retains diagnostic SE.
        mask = a.horizon == h
        lost = a.replicate.map(m[1 + h]).eq(1)
        for flag in (0, 1):
            yes = saved[c].get((c, h, flag, True), 0)
            no = saved[c].get((c, h, flag, False), 0)
            assert not (yes and no)
            first = mask & (a.replicate < 2) & (a.flagged == flag)
            assert sum(first & (a.arm == "rule")) == yes + no
            if yes:
                lost |= first
        a.loc[mask & lost & (a.withheld == 0), ["covered", "withheld", "status"]] = [
            0,
            1,
            D.CONSTANT_NODE_STATUS,
        ]
        assert not m[1].sum()
        masks = pd.read_csv(root / ("mask-" + c + ".csv"), header=None, index_col=0)
        masks.index += 2
        shown = set(
            rows.loc[
                (rows.cell == c)
                & (rows.horizon == h)
                & (rows.arm == "rule")
                & (rows.withheld == 0),
                "replicate",
            ]
        )
        ids = m.index.intersection(list(shown))
        assert (m.loc[ids, h + 1].astype(bool) == masks.loc[ids, h].astype(bool)).all()
        print(c, "after", D.gate_table(a).to_string(index=False))
        print(c, "worst", D.gate_table(a, {c: len(missing)}).to_string(index=False))


def summary():
    for key in jobs:
        if key in cells or key.startswith("b_"):
            continue
        a = collect(key)
        if key.startswith("more_"):
            a = pd.concat(
                [
                    pd.read_csv(
                        root / ("pilot-" + key[5:] + ".csv"), header=None, index_col=0
                    ),
                    a,
                ]
            )
            for t in (0, 9, 18):
                for hit in (False, True):
                    b = a[((a[t + 2] > 0) == hit) & (a[t + 6] == 1)]
                    report((key, 1 + t // 9, hit), b[t + 7])
                    report("with boundary", b.loc[b[t + 5] > 0, t + 7])
                    report("no boundary", b.loc[b[t + 5] == 0, t + 7])
                    report("first hit", b.loc[b[2] > 0, t + 7])
                    report("no first hit", b.loc[b[2] == 0, t + 7])
        elif key.startswith("hot"):
            a = pd.concat(
                [
                    pd.read_csv(
                        root / ("stress-" + key[3:] + ".csv"), header=None, index_col=0
                    ),
                    a,
                ]
            )
            for group, g in a.groupby([1, 4, 5]):
                report((key, group), g[6])
        else:
            for t in [0] if key.startswith("mean") else [0, 7]:
                keep = a[t + 3] == 1
                hit = a[t + 1] > 0
                print(
                    key,
                    t,
                    a[t + 2].value_counts().to_dict(),
                    "SE/SD",
                    a.loc[keep, t + 7].mean() / a.loc[keep, t + 6].std(),
                )
                for label, mask in [
                    ("all", a.index >= 0),
                    ("clean", a[t + 4] == 1),
                    ("hit", hit),
                    ("returned", hit & keep),
                    ("no hit", ~hit),
                ]:
                    report(label, a.loc[mask, t + 5])


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "list":
        for k, i, *_ in tasks():
            print(k, i)
    elif cmd == "reduce":
        for k in jobs:
            collect(k)
        audit()
        bgates()
        summary()
    else:
        work(cmd, int(sys.argv[2]))
