"""Design inventory only. No seed generation, timing, queue generation or fitted library."""

from forms import *
from replay import spent, Counter
from math import ceil, log, erf, sqrt
from hashlib import sha256
from scipy.optimize import linprog
from itertools import product

# n, b,c,m,d, levels, nominal pi, diagnostic
F = [
    (n, 0, 0, 48, 0, l, 0.5, "level/row")
    for n, l in product((2301, 9201, 18401), (33, 128, 255))
]
F += [
    (3651, 180, 32, 8, 8, 80, 0.08, "binary screen"),
    (8101, 5, 5, 40, 10, 96, 0.5, "mid majority"),
    (15301, 16, 20, 12, 112, 200, 0.25, "dense majority"),
    (27001, 40, 40, 16, 24, 64, 0.05, "rare mix"),
    (42001, 0, 10, 0, 32, 0, 0.35, "long dense"),
    (751, 8, 8, 0, 8, 0, 0.3, "small floor"),
]
rare = (12101, 0, 0, 0, 180, 0, 0.025, "rare dense")
L = [
    (n, 0, p // 5, 0, p - p // 5, 0, 0.5, "coded dense edge")
    for p in (320, 344, 353)
    for n in (ceil(1.5625 * p) + 1, ceil(1.6 * p) + 1)
]
L += [
    (501, 320, 0, 0, 0, 0, 0.5, "binary"),
    (501, 160, 0, 0, 160, 0, 0.5, "half"),
    (501, 0, 0, 0, 320, 0, 0.5, "dense"),
    (501, 0, 0, 320, 0, 72, 0.5, "mid"),
    (641, 0, 64, 0, 256, 0, 0.5, "shoulder"),
    (801, 0, 64, 0, 256, 0, 0.5, "k2"),
    (751, 8, 8, 0, 8, 0, 0.5, "small floor"),
    (15301, 16, 20, 12, 112, 200, 0.5, "wide"),
    (42001, 0, 10, 0, 32, 0, 0.5, "long"),
]
prior = {r[0] for r in F + L + [rare]}
long_mid = (60001, 0, 0, 24, 0, 96, 0.5, "long mid")
rare_mid = (11003, 0, 0, 96, 0, 96, 0.04, "rare mid")
mixed = [
    (557, 285, 0, 0, 70, 0, 0.5, "mixed edge"),
    (643, 285, 0, 0, 70, 0, 0.5, "mixed shoulder"),
    (169, 85, 0, 21, 0, 0, 0.5, "mixed narrow"),
]
F.append(long_mid)
L.extend(mixed)
# Exact grid additions
GF = [
    (n, 0, 0, p, 0, l, 0.5, "grid mid")
    for n, p, l in product((1800, 21000), (24, 80), (48, 192))
]
GF.append((90000, 0, 0, 24, 0, 64, 0.5, "grid long mid"))
GL = [
    (n, b, 0, 0, p - b, 0, 0.5, "grid edge")
    for p in (324, 352)
    for n in (ceil(1.5625 * p), ceil(1.8 * p))
    for b in (0, p // 2, p)
]
eng = {
    "ate_binary_outcome_20k": 17101,
    "ipsi_outcome_last": 7901,
    "ipsi_treatment_first": 8501,
    "ipsi_treatment_last": 8001,
    "longitudinal_censoring": 8002,
    "rare_survival_censoring": 6501,
    "rare_survival_hazard": 3001,
    "ate_outcome": 3901,
}
old = {r["rows"] for r in grid + single}
assert all(
    "rows" in r or any(x["design"] == r["design"] for x in single) for r in spent
)
new = {d[0] for d in F + L + [rare, rare_mid]} | set(eng.values())
added = [r[0] for r in mixed + [rare_mid, long_mid]]
assert len(added) == len(set(added))
for label, counts in (
    ("grid", {r["rows"] for r in grid} | {r[0] for r in GF + GL}),
    ("spent", {r["rows"] for r in single}),
    ("prior tests", prior | set(eng.values())),
):
    print("added", added, "intersection with", label, sorted(set(added) & counts))
    assert not counts.intersection(added)
assert (90000, 0, 0, 24, 0) not in {(r["rows"], *r["counts"]) for r in grid}
print(sorted(old), new & old)
assert new.isdisjoint(old | {d[0] for d in GF + GL})
print("distinct n old,new, common", len(old), len(new), old & new)
print("engine n", eng)


def data(rows, cls):
    return np.array(
        [[n, b, c, m, d, pi if cls else 0.5, 1] for n, b, c, m, d, l, pi, k in rows]
    )


def coord(r, forest):
    n, b, c, m, d, pi, _ = r
    return [log(n), b, c, *([m, d] if forest else [m + d]), min(pi, 1 - pi), 1]


def hull(P, x):
    return linprog(
        np.zeros(len(P)),
        A_eq=np.array(P).T,
        b_eq=x,
        method="highs",
        options={"threads": 1},
    ).success


from scipy.optimize import OptimizeWarning
import warnings

warnings.simplefilter("ignore", OptimizeWarning)
grid_s = test_s = 0
gates = []
ordinary = triples = records = 0
for j, key in enumerate(pairs):
    cls = j == 0
    forest = j < 2
    tests = (F + [rare, rare_mid] if cls else F) if forest else L
    adds = GF if forest else GL
    a, _ = sample(key)
    if not forest:
        a = a[0.8 * a[:, 0] >= 1.25 * a[:, 1:5].sum(axis=1)]
    form = ("width" if cls else "scan") if forest else "LB"
    t = fit(a, form, cls)
    g = [d for d in grid if (d["member"], d["task"]) == key and not d["filler"]]
    gd = {r["cell"]: r for r in g if r["kind"] != "triple"}
    s = sum(d["reps"] * d["wall_s"] for d in g)
    est = lambda v: max(0.5, float(v)) + 0.05
    extra = predict(t, data(adds, cls), form)
    gs = sum(est(v) * (1 if forest and v >= 60 else 3) for v in extra)
    grid_s += s + gs
    ordinary += len(gd) + len(adds)
    triples += len({r["cell"] for r in g if r["kind"] == "triple"})
    records += len(g) + sum(1 if forest and v >= 60 else 3 for v in extra)
    print(
        key,
        "grid ordinary, triples, records, h, added, heavy added, h",
        len(gd),
        len({r["cell"] for r in g if r["kind"] == "triple"}),
        len(g),
        s / 3600,
        len(adds),
        sum(int(v >= 60) for v in extra),
        gs / 3600,
    )
    print("extra estimates", extra.round(3))
    P = [
        coord(
            [
                r["rows"],
                *map(int, r["design"].split("|s")[-1].split("|")[0].split("-")),
                float(r["design"].split("|pi")[1].split("|")[0]) if cls else 0.5,
                1,
            ],
            forest,
        )
        for r in gd.values()
    ]
    P.extend(coord(x, forest) for x in data(adds, cls))
    x = data(tests, cls)
    preds = predict(t, x, form)
    engines = [
        d for d in single if (d["member"], d["task"]) == key and d["kind"] == "engine"
    ]
    gates.append(len(tests) + len(engines))
    for z, w, v in zip(tests, x, preds):
        print(*z, round(float(v), 4), "in" if hull(P, coord(w, forest)) else "OUT")
    test_s += 3 * (
        sum(est(v) for v in preds)
        + sum(est(d["cpu_s_raw"]) for d in engines)
        + sum(est(v) for v, z in zip(preds, tests) if z[0] in [751, 15301])
    )
print("gated", gates, "hours grid, tests", grid_s / 3600, test_s / 3600)


def normal(z):
    return 0.5 * (1 + erf(z / sqrt(2)))


def prob(theta, sd):
    def med(x):
        z = normal(x / sd)
        return z * z * (3 - 2 * z)

    return med(log(theta * 1.5)) - med(log(theta / 1.5))


panel = 0
for m in sorted({d["member"] for d in grid}):
    vals = defaultdict(list)
    for d in grid:
        if (
            d["member"] == m
            and not d["filler"]
            and d["threads"] == 1
            and d["kind"] != "triple"
        ):
            vals[d["cell"]].append(d["wall_s"] * d["reps"])
    for side in (0, 1):
        v = sorted(
            (median(v), k)
            for k, v in vals.items()
            if len(v) == 3 and sha256(k.encode()).digest()[0] % 2 == side
        )[:20]
        assert len(v) == 20
        print("state panel", m, side, len(v), sum(x for x, k in v), v[-1][0])
        panel += sum(x for x, k in v)
for key, N in zip(pairs, gates):
    vals = defaultdict(list)
    for d in grid:
        if (d["member"], d["task"]) == key and not d["filler"] and d["threads"] == 1:
            vals[d["cell"]].append(log(d["cpu_s"]))
    v = [np.var(v, ddof=1) for v in vals.values() if len(v) == 3]
    print(key, "triplicate cells, pooled log sd", len(v), sqrt(sum(v) / len(v)))
    for sd in (sqrt(sum(v) / len(v)), 0.05, 0.1):
        for r in (1.45, 1.55, 1.70):
            print("sd factor pass", sd, r, prob(r, sd) ** N)
        for e in (0, 0.1, 0.2, 0.3):
            print(
                "sd err, pass + and -",
                sd,
                e,
                *[round(prob(1 + s * e, sd) ** N, 8) for s in (1, -1)],
            )
print("panel seconds/window", panel)
for windows in (16, 18, 19, 22):
    total = 1 + (grid_s + test_s + windows * (panel + 40)) / 3600
    print(
        "windows, hours, cores*h, USD list and realized",
        windows,
        total,
        4 * total,
        total * 0.363,
        total * 6 / 14.94,
    )
print(
    "family lower bound both readings sd .10 at truth",
    1 - 2 * sum(gates) * (1 - prob(1, 0.1)),
)
print("single bad cell 1.70, power sd .10", 1 - prob(1.7, 0.1))
print("two marginal readings, union lower bounds at sd .10")
for count in gates:
    for e in (0.1, 0.2, 0.3):
        print(
            count,
            e,
            [
                round(max(0, 1 - 2 * count * (1 - prob(1 + sign * e, 0.1))), 6)
                for sign in [1, -1]
            ],
        )
print(
    "old grid nonfiller actual wall h",
    sum(r["wall_s"] * r["reps"] for r in grid if not r["filler"]) / 3600,
)
print("old window count", len(set(d["window"] for d in grid)))
assert len(set(eng.values())) == len(eng)
assert not set(eng.values()) & {d[0] for d in F + L + [rare]}
assert all(0.8 * n >= 1.25 * (b + c + m + d) for n, b, c, m, d, *_ in L)
assert len(set(F)) == len(F) and len(set(L)) == len(L)
print(
    "window ceiling by block without overrun, balanced",
    3 * ceil((grid_s + test_s) / (3 * 1800)),
)
print(
    "ordinary grid, triples, test, thread, planned records",
    ordinary,
    triples,
    sum(gates),
    6,
    records + 3 * (sum(gates) + 6),
)
print(
    "ten hour allowance at listed price",
    10 * 0.363,
    "at attempt4 realized rate",
    10 * 6 / 14.94,
)
