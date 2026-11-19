"""J2d stage 0: the retention-guard constants and their check. Usage: fit2.py OUT.json GRID.jsonl ...

Per family the draw prediction is c0 + 8 n * sum_k c_k x_k over the count terms x_k of ``counts``.
The constants are the linear program that minimizes the total prediction over the family's fitted
cells subject to covering every completed fitted peak, c >= 0; the guard uses them times MARGIN.
Fitted cells: every completed cell with repeats 1, no bootstrap and no censoring. Checked cells
(not fitted): repeats (prediction times repeats), bootstrap at n_jobs = 1 (prediction times 2),
censoring, and the grid3 variants. Prints min, median and max of (MARGIN x prediction) / peak per
family and n, and writes the constants to OUT.json.
"""
import collections, json, sys
import numpy as np
from scipy.optimize import linprog

MARGIN = 1.25
TERMS = ["RSJ", "RT", "RTJ", "T", "TJ", "RHJ", "p", "one", "FRT", "FT", "RTB", "TB", "FTB", "BB", "TBB", "MRS"]
FAMILY = {"ltmle_eos": "ltmle", "ltmle_surv": "ltmle", "msm": "ltmle", "mtp": "ltmle_mtp",
          "sdr": "sdr", "sdr_surv": "sdr", "sdr_mtp": "sdr_mtp", "ipsi": "ipsi", "ipsi_surv": "ipsi",
          "hz_point": "hz_point", "hz_back": "hz_back", "hz_path": "hz_path"}
VARIANT = {"mtp": "mtp", "learned": "ltmle_eos", "msm": "msm", "sdr_surv": "sdr_surv", "ipsi_surv": "ipsi_surv",
           "three_level": "ltmle_eos", "weights": "ltmle_eos"}


def steps(T, H):
    return sum(range(T - H + 1, T + 1))


def survival(r):
    return r["est"] in ("ltmle_surv", "sdr_surv", "ipsi_surv", "hz_point", "hz_back", "hz_path") or r.get("surv", False)


def counts(r):
    T, R, H, J, P, F, B = r["T"], r["R"], r["H"], r.get("J", 1), r.get("P", 2), r["folds"], r.get("B", 0)
    S = steps(T, H) if survival(r) else T
    p = P + 2 * T
    return dict(RSJ=R * S * J, RT=R * T, RTJ=R * T * J, T=T, TJ=T * J, RHJ=R * H * J, p=p, one=1,
                FRT=F * R * T, FT=F * T, RTB=R * T * B, TB=T * B, FTB=F * T * B, BB=B * B, TBB=T * B * B, MRS=R * S if r["est"] == "msm" else 0)


def design(rs):
    return np.array([[8.0 * r["n"] * counts(r)[k] for k in TERMS] + [1.0] for r in rs])


def load(paths):
    rows = []
    for f in paths:
        for line in open(f):
            r = json.loads(line)
            if "variant" in r:
                r = dict(r, est=VARIANT[r["variant"]], R=1 if r["variant"] == "learned" else 2, folds=3,
                         H=r["T"], B=10 if r["variant"] == "mtp" else 0, checked=r["variant"],
                         T=2 if r["variant"] == "learned" else r["T"])
            rows.append(r)
    unique = {}
    for r in rows:  # a cell run twice (a rerun of one family) counts once; traced bytes are deterministic
        key = json.dumps({k: v for k, v in r.items() if k not in ("peak", "retained", "seconds", "error")}, sort_keys=True)
        unique.setdefault(key, r)
    return [r for r in unique.values() if r["status"] == "ok"]


def fitted(r):
    return r.get("repeats", 1) == 1 and not r.get("boot") and not r.get("censor") and "checked" not in r


def multiplier(r):
    return r.get("repeats", 1) * (2 if r.get("boot") else 1)


out, rows = sys.argv[1], load(sys.argv[2:])
by = collections.defaultdict(list)
for r in rows:
    by[FAMILY[r["est"]]].append(r)
constants = {}
for fam, rs in sorted(by.items()):
    fit = [r for r in rs if fitted(r)]
    X, y = design(fit), np.array([float(r["peak"]) for r in fit])
    used = [j for j in range(X.shape[1]) if np.any(X[:, j] != 0)]
    res = linprog(c=X[:, used].sum(axis=0) / y.mean(), A_ub=-X[:, used], b_ub=-y,
                  bounds=[(0, None)] * len(used), method="highs")
    c = np.zeros(X.shape[1]); c[used] = res.x
    constants[fam] = {k: float(v) for k, v in zip(TERMS + ["c0"], c) if v > 0}
    print(f"== {fam}: {len(fit)} fitted cells; " + ", ".join(f"{k}={v:.3g}" for k, v in constants[fam].items()))
    for n in sorted({r["n"] for r in fit}):
        sub = [r for r in fit if r["n"] == n]
        ratio = MARGIN * (design(sub) @ c) / np.array([r["peak"] for r in sub])
        print(f"   n={n:>6} ({len(sub):3d}): {ratio.min():.3f} {np.median(ratio):.3f} {ratio.max():.3f}")
    for r in (r for r in rs if not fitted(r)):
        pred = MARGIN * multiplier(r) * float((design([r]) @ c)[0])
        tag = r.get("checked") or " ".join(f"{k}={r[k]}" for k in ("repeats", "boot", "censor") if r.get(k))
        print(f"   check {r['est']} T={r['T']} R={r['R']} H={r['H']} n={r['n']} {tag}: {pred / r['peak']:.3f}")
json.dump({"margin": MARGIN, "terms": TERMS, "constants": constants}, open(out, "w"), indent=1)
print()
print("| family | " + " | ".join(TERMS + ["c0"]) + " |")
print("| --- | " + " | ".join("---:" for _ in TERMS + ["c0"]) + " |")
for fam, cs in sorted(constants.items()):
    def fmt(k):
        v = cs.get(k)
        top = max(x for key, x in cs.items() if key != "c0")
        return "" if v is None or v < 1e-3 * top and k != "c0" else (f"{v / 2**20:.2f} MiB" if k == "c0" else f"{v:.3g}")
    print(f"| {fam} | " + " | ".join(fmt(k) for k in TERMS + ["c0"]) + " |")
