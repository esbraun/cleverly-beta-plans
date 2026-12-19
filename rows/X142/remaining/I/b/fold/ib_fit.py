"""X142 I-b: fit the table-free families' draw constants and read every record against them.

Usage: ib_fit.py CONSTANTS_OUT.json > fit.out   (PYTHONPATH = cleverly-tmle src at or after #1228)

Records: ``../out/*.json`` (traced and resident) and ``rss-counts.jsonl`` (the resident records'
counts, ``rss_counts.py``).  Each record's family is its estimator's continuous family with
``_tablefree`` (``ltmle_continuous_tablefree``, ``sdr_continuous_tablefree``), for both bin
designs.  Records are selected by ``origin`` and ``set`` (design rev 3.1, "Fit"):

- fitted: traced, not sealed, origin ``width`` or ``scale``, or origin ``rerun`` with an X106 label
  part D fitted (``mtp``, ``bins``, ``bins_low``, ``dens``, ``big``, ``f10``), all at repeats 1, no
  bootstrap, no censoring, one worker;
- checked: the other traced rerun records (``band``, ``bins_check``, ``dens_check``), and every
  one-worker resident record (prediction over the resident rise);
- sealed: ``set == "final"``, read after.

The program is part D's: per family minimise the sum of prediction / peak subject to
prediction >= peak and MARGIN x prediction <= 3.5 x peak, constants >= 0.
"""
import collections, dataclasses, glob, json, os, sys

import numpy as np
from scipy.optimize import linprog

from cleverly.longitudinal import _memory_guard as G

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
H = os.path.join(os.path.dirname(os.path.dirname(B)), "H")
CEILING = float(os.environ.get("IB_CEILING", "3.5"))  # 0: no ceiling
NAMES = ["c0"] + list(G.TERMS)
FITTED_X106 = {"mtp", "bins", "bins_low", "dens", "big", "f10"}
X106 = {n: json.load(open(os.path.join(H, f"cases-{n}.json"))) for n in (2000, 5000, 20000, 100000)}
rss_counts = {json.loads(l)["id"]: json.loads(l)["counts"] for l in open(os.path.join(HERE, "rss-counts.jsonl"))}


def counts_of(r):
    c = dict(rss_counts[r["id"]] if r["mode"] == "rss" else r["counts"])
    c["horizons"] = tuple(c["horizons"])
    c["pooled"] = tuple(tuple(p) for p in c.get("pooled") or ())
    base = "ltmle_continuous" if c["estimator"] == "LTMLE" else "sdr_continuous"
    assert c["family"] in (base, base + "_index"), (r["id"], c["family"])
    c["family"] = base + "_tablefree"
    return G.FitCounts(**c)


def x106_label(r):
    if r["origin"] != "rerun":
        return None
    n, index = r["id"].split("-")[1:3]
    return X106[int(n[1:])][int(index)].get("family")


def kind(r):
    if r["set"] == "final":
        return "final"
    if r["mode"] == "rss":
        return "rss" if r["jobs"] == 1 else "jobs"
    plain = r.get("repeats", 1) == 1 and not r.get("boot") and not r.get("censor") and r.get("n_jobs", 1) == 1
    if r["origin"] in ("width", "scale") and plain:
        return "fitted"
    if r["origin"] == "rerun" and x106_label(r) in FITTED_X106 and plain and not r.get("sim"):
        return "fitted"
    return "checked"


rows = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(B, "out", "*.json")))]
rows = [r for r in rows if r.get("status") == "ok"]
for r in rows:
    r["_counts"] = counts_of(r)
    r["_kind"] = kind(r)
    r["_value"] = float(r["peak"] if r["mode"] == "traced" else r["rise"])


def row_terms(c):
    return np.array([1.0] + [8.0 * c.n * term(c) for term in G.TERMS.values()])


constants = {}
by_family = collections.defaultdict(list)
for r in rows:
    if r["_kind"] == "fitted":
        by_family[r["_counts"].family].append(r)
for fam, items in sorted(by_family.items()):
    X = np.array([row_terms(r["_counts"]) for r in items])
    y = np.array([r["_value"] for r in items])
    used = X.any(axis=0)
    scale = X[:, used].max(axis=0)
    A, b = -(X[:, used] / scale), -y
    if CEILING:
        A = np.vstack([A, G.MARGIN * X[:, used] / scale])
        b = np.concatenate([b, CEILING * y])
    res = linprog(c=((X[:, used] / scale) / y[:, None]).sum(axis=0), A_ub=A, b_ub=b,
                  bounds=[(0, None)] * int(used.sum()), method="highs")
    if not res.success:
        sys.exit(f"{fam}: {res.message}")
    coef = np.zeros(len(NAMES))
    coef[used] = res.x / scale
    constants[fam] = {name: float(v) for name, v in zip(NAMES, coef) if v > 0}
G.CONSTANTS.update(constants)
json.dump(constants, open(sys.argv[1], "w"), indent=1, sort_keys=True)


def reading(r):
    c = dataclasses.replace(r["_counts"], jobs=1)
    if r["_kind"] == "fitted":
        return G.MARGIN * G.draw_bytes(c) / r["_value"]
    return G.predicted_bytes(c) / r["_value"]


print("family / n: fitted cells, min, median, max of MARGIN x draw / traced peak")
table = collections.defaultdict(list)
for r in rows:
    if r["_kind"] == "fitted":
        table[(r["_counts"].family, r["_counts"].n)].append(reading(r))
for (fam, n), ratios in sorted(table.items()):
    a = np.array(ratios)
    print(f"{fam:26} {n:>8} {a.size:>4} {a.min():6.2f} {np.median(a):6.2f} {a.max():6.2f}")
for label in ("checked", "rss", "final"):
    print(f"\n{label} cells: predicted_bytes / {'resident rise' if label == 'rss' else 'traced peak'}")
    for r in sorted((r for r in rows if r["_kind"] == label), key=reading):
        c = r["_counts"]
        print(f"{r['id']:52} {c.family:26} {c.n:>8} {reading(r):6.2f}  T={c.n_times} R={c.plans} "
              f"F={c.folds} bins={c.bins} width={c.width} x106={x106_label(r)}")
print("\nfitted cells above 3.5:")
for r in sorted((r for r in rows if r["_kind"] == "fitted"), key=reading, reverse=True):
    if reading(r) <= 3.5:
        break
    c = r["_counts"]
    print(f"{r['id']:52} {c.family:26} {c.n:>8} {reading(r):6.2f} peak {r['_value'] / 2**20:8.0f} MiB  T={c.n_times} "
          f"R={c.plans} F={c.folds} bins={c.bins} width={c.width} x106={x106_label(r)}")
fitted = [x for v in table.values() for x in v]
print(f"\nfitted: {len(fitted)} cells, {min(fitted):.2f} to {max(fitted):.2f}")
for label in ("checked", "rss", "final"):
    vals = [reading(r) for r in rows if r["_kind"] == label]
    print(f"{label}: {len(vals)} cells, {min(vals):.2f} to {max(vals):.2f}")
print("jobs records (worker share, read later):", sum(r["_kind"] == "jobs" for r in rows))
print("\nconstants:", json.dumps(constants, indent=1, sort_keys=True))
