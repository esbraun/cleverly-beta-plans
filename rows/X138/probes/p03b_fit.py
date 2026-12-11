"""X138 p03b: fit the cost-model forms of plan-a1 rev 5 to the p02b records and price threads.

Usage:
    python rows/X138/probes/p03b_fit.py --grid GRID.jsonl [--threads CLOUD.jsonl]
        [--laptop LAPTOP.jsonl] [--out RESULTS.json]
        [--final --holdout HOLDOUT.jsonl --engine ENGINE.jsonl]

Rules (plan-a1.md items 4, 6, 7 and "Fitting and pricing rules (review 4)"):
- A cell is (task, member, family, rows, width, prevalence) of the grid's core and interior sets,
  arm "ones", one thread; its value is the median of its repeats; cells weigh equally. The shape
  is the cell's recorded (binary, coded, continuous) class counts, the width their sum.
- Forms (A) Additive, (E) Effective and (L) LogLinear (as in cleverly.learners._cost) are fitted
  by nonlinear least squares on log CPU seconds, scipy.optimize.least_squares, method "trf",
  with the declared bounds. Starts: (A) from the pure families' log-linear fits, (E) from
  rho = 1, (L) from p03's coefficients, plus 10 uniform starts within the bounds from the named
  seed stream x138-p03b-starts (sha256 of ["x138-p03b-starts", member, task, form]).
- Converged: status > 0 and, over the parameters not at a bound (least_squares' active_mask),
  Jacobian condition number below 1e8. The winner is the converged start with the lowest cost.
- Selection on the prevalence-0.5 cells: leave-one-cell-out RMSE of log seconds, each refit
  starting from the full-data winner; (A) unless another form is lower by more than 10%
  relative; within 10%, (A) over (E) over (L).
- Prevalence (classification): with the form fixed, its parameters and p1 are refitted on all
  cells; p1 enters only if it lowers the all-cell leave-one-cell-out RMSE by more than 10%
  relative. The final one-thread parameters are the all-cell fit (with or without p1).
- Boosting threads: the chosen form fitted at each cloud k (2, 4) on the thread arm's cell
  medians, CPU and wall, starting from A_1's winner. Laptop k = 8, 16: the form fitted to
  A_1(cell) x ratio_laptop(cell, k), where the ratio is the laptop's own k-thread over its k = 1
  median (CPU over CPU, wall over wall), only if the laptop's k = 2 and 4 ratios agree with the
  cloud's within 1.25x as a median over cells and per family, for CPU and for wall; otherwise
  k > 4 is left to _cost's extrapolation from k = 4 and the output says the laptop disagreed.
- Forest and lasso threads: t_k(n) = CPU_k / CPU_1 and u_k(n) = wall_k / CPU_1 on the mixed
  width-106 cells at 1k, 5k and 30k rows; the composition check needs the continuous 5k x 106
  factor within 1.25x of the mixed 5k one for each k, CPU and wall.
- --final reads the holdouts and engine designs, after the form is chosen: each (member, task)
  must be within 1.5x on each (CPU, one thread, the record's counts and prevalence).

Prints the COSTS literal for src/cleverly/learners/_cost.py and writes every number to --out.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import sys
from collections import defaultdict

import numpy as np
from scipy.optimize import least_squares

TOL = 1.5
AGREE = 1.25
COND_MAX = 1e8
REL = 0.10
N_RANDOM = 10
PURE = {"binary": 0, "coded": 1, "continuous": 2}

# p03's coefficients (the COSTS placeholder on tmle claude/x138-cost): (L)'s start.
P03 = {
    ("hist_gradient_boosting", "classification"): (-7.428225, 0.438254, 0.352247, 0.050266),
    ("hist_gradient_boosting", "regression"): (-7.244510, 0.398212, 0.299098, 0.059019),
    ("lasso", "classification"): (-15.195038, 1.295263, 1.646310, -0.073455),
    ("lasso", "regression"): (-7.139050, 0.282006, -0.293139, 0.098794),
    ("random_forest", "classification"): (-10.975623, 1.212744, 0.334409, 0.0),
    ("random_forest", "regression"): (-11.544011, 1.255135, 0.759610, 0.0),
}

# ------------------------------------------------------------------------------------------
# Forms: log seconds as a function of params, log rows and the (m, 3) class counts.
# ------------------------------------------------------------------------------------------

NAMES = {
    "A": ["f0", "f1", "beta", "g0_bin", "g0_cod", "g0_cont", "g1_bin", "g1_cod", "g1_cont"],
    "E": ["log_c", "a", "b", "ab", "r0_cod", "r0_cont", "r1_cod", "r1_cont"],
    "L": ["log_c", "a", "b", "ab", "d_cod", "d_cont", "e_cod", "e_cont"],
}
BOUNDS = {
    "A": ([-30, 0, 0.2, -30, -30, -30, 0, 0, 0], [10, 2.5, 1.5, 10, 10, 10, 2.5, 2.5, 2.5]),
    "E": ([-30, 0, 0, 0, -10, -10, -1, -1], [10, 2.5, 2.5, 2.5, 10, 10, 1, 1]),
    "L": ([-30, 0, 0, 0, -10, -10, -10, -10], [10, 2.5, 2.5, 2.5, 10, 10, 10, 10]),
}
# "Other slopes [0, 2.5]": a, b and the cross term ab (p03's negative lasso-classifier ab is
# clipped into the bounds as (L)'s start).


def log_seconds(form: str, p: np.ndarray, lr: np.ndarray, counts: np.ndarray) -> np.ndarray:
    w = np.maximum(counts.sum(axis=1), 1.0)
    lw = np.log(w)
    if form == "A":
        f0, f1, beta = p[0], p[1], p[2]
        terms = [f0 + f1 * lr]
        for j in range(3):
            cj = counts[:, j]
            with np.errstate(divide="ignore"):
                lcj = np.where(cj > 0, np.log(np.maximum(cj, 1e-300)), -np.inf)
            terms.append((beta - 1.0) * lw + lcj + p[3 + j] + p[6 + j] * lr)
        return np.logaddexp.reduce(np.vstack(terms), axis=0)
    if form == "E":
        rho_c = np.exp(p[4] + p[6] * lr)
        rho_k = np.exp(p[5] + p[7] * lr)
        lW = np.log(np.maximum(counts[:, 0] + rho_c * counts[:, 1] + rho_k * counts[:, 2], 1.0))
        return p[0] + p[1] * lr + p[2] * lW + p[3] * lr * lW
    q_c, q_k = counts[:, 1] / w, counts[:, 2] / w
    return (p[0] + p[1] * lr + p[2] * lw + p[3] * lr * lw
            + q_c * (p[4] + p[6] * lr) + q_k * (p[5] + p[7] * lr))


def logit(prev: np.ndarray) -> np.ndarray:
    prev = np.clip(prev, 1e-6, 1 - 1e-6)
    return np.log(prev / (1 - prev))


class Data:
    def __init__(self, cells: list[dict], value: str = "cpu"):
        self.cells = cells
        self.lr = np.log(np.array([c["rows"] for c in cells], float))
        self.counts = np.array([c["counts"] for c in cells], float)
        self.lp = logit(np.array([c["prev"] if c["prev"] is not None else 0.5 for c in cells]))
        self.y = np.log(np.maximum(np.array([c[value] for c in cells], float), 1e-3))

    def subset(self, keep: np.ndarray) -> Data:
        out = object.__new__(Data)
        out.cells = [c for c, k in zip(self.cells, keep, strict=True) if k]
        out.lr, out.counts, out.lp, out.y = (self.lr[keep], self.counts[keep], self.lp[keep],
                                             self.y[keep])
        return out


def predict(form: str, p: np.ndarray, d: Data, prev: bool) -> np.ndarray:
    k = len(NAMES[form])
    out = log_seconds(form, p[:k], d.lr, d.counts)
    return out + p[k] * d.lp if prev else out


def bounds(form: str, prev: bool):
    lo, hi = list(BOUNDS[form][0]), list(BOUNDS[form][1])
    if prev:
        lo.append(-5.0)
        hi.append(5.0)
    return np.array(lo, float), np.array(hi, float)


def inside(x: np.ndarray, lo: np.ndarray, hi: np.ndarray) -> np.ndarray:
    span = hi - lo
    return np.clip(x, lo + 1e-6 * span, hi - 1e-6 * span)


def fit_one(form: str, d: Data, x0: np.ndarray, prev: bool):
    lo, hi = bounds(form, prev)
    res = least_squares(lambda p: predict(form, p, d, prev) - d.y, inside(x0, lo, hi),
                        bounds=(lo, hi), method="trf", x_scale="jac", max_nfev=20_000)
    free = res.active_mask == 0
    jac = res.jac[:, free]
    cond = float(np.linalg.cond(jac)) if jac.size else 0.0
    converged = bool(res.status > 0 and math.isfinite(cond) and cond < COND_MAX)
    return {"x": res.x, "cost": float(res.cost), "status": int(res.status), "cond": cond,
            "converged": converged,
            "at_bound": [NAMES[form][i] if i < len(NAMES[form]) else "p1"
                         for i in np.flatnonzero(~free)]}


def stream(*parts) -> np.random.Generator:
    digest = hashlib.sha256(json.dumps(["x138-p03b-starts", *parts]).encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "little"))


def loglinear(d: Data, keep: np.ndarray, cross: bool):
    lr, lw = d.lr[keep], np.log(d.counts[keep].sum(axis=1))
    cols = [np.ones_like(lr), lr, lw] + ([lr * lw] if cross else [])
    coef, *_ = np.linalg.lstsq(np.column_stack(cols), d.y[keep], rcond=None)
    return coef


def declared_starts(form: str, d: Data, key: tuple[str, str]) -> list[np.ndarray]:
    if form == "A":
        g0, g1, b = [], [], []
        for family, j in PURE.items():
            keep = np.array([c["family"] == family for c in d.cells])
            c0, c1, c2 = loglinear(d, keep, cross=False)
            g0.append(c0)
            g1.append(c1)
            b.append(c2)
        beta = float(np.clip(np.median(b), 0.2, 1.5))
        f0 = math.log(0.5 * float(np.exp(d.y.min())))
        return [np.array([f0, 0.5, beta, *g0, *g1])]
    if form == "E":
        c = loglinear(d, np.ones(len(d.cells), bool), cross=True)
        return [np.array([*c, 0.0, 0.0, 0.0, 0.0])]
    return [np.array([*P03[key], 0.0, 0.0, 0.0, 0.0])]


def fit_form(form: str, d: Data, key: tuple[str, str]):
    lo, hi = bounds(form, False)
    rng = stream(key[0], key[1], form)
    starts = declared_starts(form, d, key) + [rng.uniform(lo, hi) for _ in range(N_RANDOM)]
    fits = [fit_one(form, d, x0, False) for x0 in starts]
    good = [f for f in fits if f["converged"]]
    summary = {"starts": len(fits), "converged": len(good)}
    if not good:
        return None, summary
    best = min(good, key=lambda f: f["cost"])
    return best, summary


def loo_rmse(form: str, d: Data, x0: np.ndarray, prev: bool) -> tuple[float, int]:
    errs, unconverged = [], 0
    for i in range(len(d.cells)):
        keep = np.arange(len(d.cells)) != i
        f = fit_one(form, d.subset(keep), x0, prev)
        unconverged += not f["converged"]
        errs.append(float(predict(form, f["x"], d.subset(~keep), prev)[0] - d.y[i]))
    return float(np.sqrt(np.mean(np.square(errs)))), unconverged


def choose(scores: dict[str, float]) -> str:
    order = [f for f in ("A", "E", "L") if f in scores]
    chosen = order[0]
    for other in order[1:]:
        if scores[other] < scores[chosen] * (1 - REL):
            chosen = other
    return chosen


# ------------------------------------------------------------------------------------------
# Records -> cells
# ------------------------------------------------------------------------------------------


def read(path: str | None) -> list[dict]:
    if not path:
        return []
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def cells_of(records: list[dict]) -> dict[tuple, dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in records:
        key = (r["task"], r["member"], r["family"], r["rows"], r["width"], r["prev"],
               r.get("threads", 1))
        groups[key].append(r)
    out = {}
    for key, rs in groups.items():
        out[key] = {"task": key[0], "member": key[1], "family": key[2], "rows": key[3],
                    "width": key[4], "prev": key[5], "threads": key[6],
                    "counts": rs[0]["counts"], "repeats": len(rs),
                    "cpu": statistics.median(r["cpu_s"] for r in rs),
                    "wall": statistics.median(r["wall_s"] for r in rs)}
    return out


# ------------------------------------------------------------------------------------------
# Literals
# ------------------------------------------------------------------------------------------


def literal(form: str, p) -> str:
    p = [round(float(v), 6) for v in p]
    if form == "A":
        return (f"Additive(f0={p[0]}, f1={p[1]}, beta={p[2]}, g0=({p[3]}, {p[4]}, {p[5]}), "
                f"g1=({p[6]}, {p[7]}, {p[8]}))")
    if form == "E":
        return (f"Effective(log_c={p[0]}, a={p[1]}, b={p[2]}, ab={p[3]}, r0=({p[4]}, {p[5]}), "
                f"r1=({p[6]}, {p[7]}))")
    return (f"LogLinear(log_c={p[0]}, a={p[1]}, b={p[2]}, ab={p[3]}, d=({p[4]}, {p[5]}), "
            f"e=({p[6]}, {p[7]}))")


def model_seconds(form: str, p, rows: float, counts, prev=None, p1: float = 0.0) -> float:
    d = object.__new__(Data)
    d.lr = np.log(np.array([float(rows)]))
    d.counts = np.array([counts], float)
    ls = log_seconds(form, np.asarray(p[: len(NAMES[form])]), d.lr, d.counts)[0]
    if p1:
        ls += p1 * float(logit(np.array([prev if prev is not None else 0.5]))[0])
    return float(math.exp(ls))


# ------------------------------------------------------------------------------------------
# Main
# ------------------------------------------------------------------------------------------


def one_thread(grid: dict[tuple, dict], key: tuple[str, str], log: list[str]) -> dict | None:
    member, task = key
    all_cells = [c for c in grid.values()
                 if (c["member"], c["task"]) == key and c["threads"] == 1]
    half = [c for c in all_cells if c["prev"] == 0.5]
    if len(half) < 12:
        log.append(f"{key}: {len(half)} prevalence-0.5 cells; skipped")
        return None
    d = Data(half)
    fits, scores, loo_unconv, summaries = {}, {}, {}, {}
    for form in ("A", "E", "L"):
        best, summary = fit_form(form, d, key)
        summaries[form] = summary
        if best is None:
            log.append(f"{key} {form}: no converged start of {summary['starts']}; excluded")
            continue
        fits[form] = best
        scores[form], loo_unconv[form] = loo_rmse(form, d, best["x"], False)
        log.append(f"{key} {form}: {summary['converged']}/{summary['starts']} starts converged; "
                   f"in-sample RMSE {math.sqrt(2 * best['cost'] / len(half)):.3f}; LOCO RMSE "
                   f"{scores[form]:.3f} ({loo_unconv[form]} refits unconverged); cond "
                   f"{best['cond']:.2e}; at bound {best['at_bound']}")
    if not fits:
        return None
    form = choose(scores)
    log.append(f"{key}: chosen {form} on {len(half)} cells")
    result = {"form": form, "cells_selection": len(half), "scores": scores,
              "loco_unconverged": loo_unconv, "starts": summaries,
              "fit_selection": {f: fits[f]["x"].tolist() for f in fits}}
    params, p1, prev_scores = fits[form]["x"], 0.0, None
    if task == "classification" and len(all_cells) > len(half):
        da = Data(all_cells)
        base = fit_one(form, da, params, False)
        with_p = fit_one(form, da, np.append(params, 0.0), True)
        s0, _ = loo_rmse(form, da, base["x"], False)
        s1, _ = loo_rmse(form, da, with_p["x"], True)
        prev_scores = {"without_p1": s0, "with_p1": s1, "p1": float(with_p["x"][-1])}
        if s1 < s0 * (1 - REL) and with_p["converged"]:
            params, p1 = with_p["x"][:-1], float(with_p["x"][-1])
        else:
            params = base["x"]
        log.append(f"{key}: prevalence LOCO RMSE without p1 {s0:.3f}, with p1 {s1:.3f} "
                   f"(p1 {with_p['x'][-1]:.3f}); p1 {'enters' if p1 else 'does not enter'}")
    result.update({"params": [float(v) for v in params], "p1": p1, "prevalence": prev_scores,
                   "cells_final": len(all_cells)})
    return result


def threaded(form: str, a1: list[float], cells: list[dict], value: str):
    d = Data(cells, value)
    f = fit_one(form, d, np.array(a1), False)
    rmse = math.sqrt(2 * f["cost"] / len(cells))
    return f, rmse


def ratio_table(thread_cells: dict[tuple, dict], member: str, task: str, ks) -> dict:
    """(family, rows, width) -> {k: (cpu_k / cpu_1, wall_k / wall_1, wall_k / cpu_1)}."""
    base = {}
    for c in thread_cells.values():
        if (c["member"], c["task"], c["threads"]) == (member, task, 1):
            base[(c["family"], c["rows"], c["width"])] = c
    out: dict[tuple, dict] = defaultdict(dict)
    for c in thread_cells.values():
        cell = (c["family"], c["rows"], c["width"])
        if (c["member"], c["task"]) == (member, task) and c["threads"] in ks and cell in base:
            b = base[cell]
            out[cell][c["threads"]] = (c["cpu"] / b["cpu"], c["wall"] / b["wall"],
                                       c["wall"] / b["cpu"])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", required=True)
    ap.add_argument("--threads")
    ap.add_argument("--laptop")
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--holdout")
    ap.add_argument("--engine")
    ap.add_argument("--out")
    args = ap.parse_args()

    log: list[str] = []
    grid_records = [r for r in read(args.grid)
                    if r["set"] in ("core", "interior") and r["arm"] == "ones"]
    grid = cells_of(grid_records)
    cloud = cells_of(read(args.threads))
    laptop = cells_of(read(args.laptop))
    results: dict[str, dict] = {}
    costs: dict[tuple[str, str], str] = {}
    keys = sorted({(c["member"], c["task"]) for c in grid.values()})
    for key in keys:
        member, task = key
        res = one_thread(grid, key, log)
        if res is None:
            continue
        form, a1 = res["form"], res["params"]
        cpu_forms = {1: literal(form, a1)}
        wall_forms: dict[int, str] = {}
        cpu_factor: dict[int, list] = {}
        wall_factor: dict[int, list] = {}
        if member == "hist_gradient_boosting" and cloud:
            res["threads"] = {}
            for k in (2, 4):
                cells = [c for c in cloud.values()
                         if (c["member"], c["task"], c["threads"]) == (member, task, k)]
                if len(cells) < 10:
                    log.append(f"{key} k={k}: {len(cells)} cloud thread cells; not priced")
                    continue
                for value, target in (("cpu", cpu_forms), ("wall", wall_forms)):
                    f, rmse = threaded(form, a1, cells, value)
                    target[k] = literal(form, f["x"])
                    res["threads"][f"{value}_{k}"] = {"params": f["x"].tolist(), "rmse": rmse,
                                                      "converged": f["converged"],
                                                      "at_bound": f["at_bound"]}
                    log.append(f"{key} {value} k={k}: {len(cells)} cells, RMSE {rmse:.3f}, "
                               f"converged {f['converged']}")
            if laptop:
                agree = agreement(cloud, laptop, member, task, log)
                res["laptop_agrees"] = agree
                if agree:
                    lap = ratio_table(laptop, member, task, (8, 16))
                    for k in (8, 16):
                        for value, idx, target in (("cpu", 0, cpu_forms), ("wall", 1, wall_forms)):
                            pseudo = []
                            for (family, rows, width), ratios in lap.items():
                                if k not in ratios:
                                    continue
                                ref = next(c for c in laptop.values()
                                           if (c["member"], c["task"], c["family"], c["rows"],
                                               c["width"], c["threads"])
                                           == (member, task, family, rows, width, 1))
                                s = model_seconds(form, a1, rows, ref["counts"]) * ratios[k][idx]
                                pseudo.append({"rows": rows, "counts": ref["counts"],
                                               "prev": 0.5, "family": family, value: s})
                            if len(pseudo) < 10:
                                continue
                            f, rmse = threaded(form, a1, pseudo, value)
                            target[k] = literal(form, f["x"])
                            res["threads"][f"{value}_{k}"] = {"params": f["x"].tolist(),
                                                              "rmse": rmse,
                                                              "converged": f["converged"]}
                            log.append(f"{key} {value} k={k} (laptop ratios): {len(pseudo)} "
                                       f"cells, RMSE {rmse:.3f}, converged {f['converged']}")
                else:
                    log.append(f"{key}: laptop disagrees; k > 4 from k = 4 (extrapolated)")
        elif member in ("random_forest", "lasso") and cloud:
            table = ratio_table(cloud, member, task, (2, 4))
            res["factors"] = {}
            for k in (2, 4):
                pts = sorted((rows, r[k]) for (fam, rows, w), r in table.items()
                             if fam == "mixed" and w == 106 and k in r)
                if len(pts) < 3:
                    log.append(f"{key} k={k}: {len(pts)} mixed factor cells; not priced")
                    continue
                cpu_factor[k] = [(rows, round(r[0], 4)) for rows, r in pts]
                wall_factor[k] = [(rows, round(r[2], 4)) for rows, r in pts]
                mixed5 = dict(pts).get(5_000)
                cont5 = table.get(("continuous", 5_000, 106), {}).get(k)
                if mixed5 and cont5:
                    rc, rw = cont5[0] / mixed5[0], cont5[2] / mixed5[2]
                    ok = max(rc, 1 / rc) <= AGREE and max(rw, 1 / rw) <= AGREE
                    res["factors"][f"composition_{k}"] = {"cpu": rc, "wall": rw, "pass": ok}
                    log.append(f"{key} k={k}: composition check continuous/mixed at 5k: CPU "
                               f"{rc:.3f}, wall {rw:.3f} -> {'PASS' if ok else 'FAIL'}")
                res["factors"][f"cpu_{k}"] = cpu_factor[k]
                res["factors"][f"wall_{k}"] = wall_factor[k]
        parts = [f"{{{', '.join(f'{k}: {v}' for k, v in cpu_forms.items())}}}"]
        if wall_forms:
            parts.append(f"wall={{{', '.join(f'{k}: {v}' for k, v in wall_forms.items())}}}")
        if cpu_factor:
            parts.append(f"cpu_factor={{{', '.join(f'{k}: {tuple(v)}' for k, v in cpu_factor.items())}}}")
            parts.append(f"wall_factor={{{', '.join(f'{k}: {tuple(v)}' for k, v in wall_factor.items())}}}")
        if res["p1"]:
            parts.append(f"p1={round(res['p1'], 6)}")
        costs[key] = f"MemberCost({', '.join(parts)})"
        results[f"{member}|{task}"] = res

    if args.final:
        check_final(results, read(args.holdout), read(args.engine), log)

    print("\n".join(log))
    print("\nCOSTS: dict[tuple[str, str], MemberCost] = {")
    for (member, task), text in costs.items():
        print(f'    ("{member}", "{task}"): {text},')
    print("}")
    if args.out:
        with open(args.out, "w") as fh:
            json.dump({"results": results, "log": log,
                       "costs": {f"{m}|{t}": v for (m, t), v in costs.items()}}, fh, indent=1)


def agreement(cloud, laptop, member, task, log) -> bool:
    c_tab = ratio_table(cloud, member, task, (2, 4))
    l_tab = ratio_table(laptop, member, task, (2, 4))
    ok = True
    for k in (2, 4):
        for idx, value in ((0, "cpu"), (1, "wall")):
            per_cell = {cell: l_tab[cell][k][idx] / c_tab[cell][k][idx]
                        for cell in c_tab.keys() & l_tab.keys()
                        if k in c_tab[cell] and k in l_tab[cell]}
            if not per_cell:
                log.append(f"{(member, task)} k={k} {value}: no shared cells; disagreement")
                return False
            overall = statistics.median(per_cell.values())
            fams = defaultdict(list)
            for (family, _, _), r in per_cell.items():
                fams[family].append(r)
            fam_med = {f: statistics.median(v) for f, v in fams.items()}
            within = [overall, *fam_med.values()]
            this = all(max(r, 1 / r) <= AGREE for r in within)
            ok &= this
            log.append(f"{(member, task)} k={k} {value}: laptop/cloud ratio median {overall:.3f}; "
                       + ", ".join(f"{f} {v:.3f}" for f, v in sorted(fam_med.items()))
                       + f" -> {'agree' if this else 'DISAGREE'}")
    return ok


def check_final(results, holdouts, engine, log) -> None:
    for name, records in (("holdout", holdouts), ("engine", engine)):
        for c in cells_of(records).values():
            res = results.get(f"{c['member']}|{c['task']}")
            if res is None:
                continue
            pred = model_seconds(res["form"], res["params"], c["rows"], c["counts"], c["prev"],
                                 res["p1"])
            ratio = pred / max(c["cpu"], 1e-3)
            ok = 1 / TOL <= ratio <= TOL
            res.setdefault(name, []).append({"family": c["family"], "rows": c["rows"],
                                             "counts": c["counts"], "measured": c["cpu"],
                                             "predicted": pred, "ratio": ratio, "pass": ok})
            log.append(f"{name} {c['member']}|{c['task']} {c['family']} {c['rows']}x"
                       f"{sum(c['counts'])}: measured {c['cpu']:.2f}s predicted {pred:.2f}s "
                       f"ratio {ratio:.3f} {'PASS' if ok else 'FAIL'}")
    for name, res in results.items():
        checks = res.get("holdout", []) + res.get("engine", [])
        res["priced"] = all(c["pass"] for c in checks)
        log.append(f"{name}: {'priced' if res['priced'] else 'SHIPS UNPRICED'}")


if __name__ == "__main__":
    sys.exit(main())
