"""X138 p02c window state model, band test and validity checks (plan-a1-rev7.md, section 2).

Shared by ``p02c_calibrate.py`` (online state checks, top-up, final state) and ``p03c_fit.py``
(state table, V1, slope check, mutation controls). Reads grid records and the ledger only; this
module never opens ``sealed.jsonl``.

Model, on single-thread grid records of ``pass`` windows in cells with records in two or more
windows: ``log cpu = theta_cell + sigma_group + error``, by alternating weighted means with Huber
weights (cut 1.5 robust sd, scale 1.4826 x MAD, reweighted every 10 sweeps, 200 sweeps). The group
is (window, member) for the member model and the window for the pooled model.

``S(w, m) = exp(sigma(w, m) - median over member-estimable windows of sigma(., m))``. A
(window, member) with fewer than ``state_min_fits`` repeat fits takes the window's pooled state
when the window has that many repeat fits in all; otherwise the window is not estimable. Windows
outside the largest connected set (cells shared between windows) are not estimable.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections import defaultdict

import numpy as np

MEMBERS = ("hist_gradient_boosting", "random_forest", "lasso")

# Rev 7.0 keys. The committed queue.json predates them, so the harness takes them from here and
# records the values used on the launch line; p03c reads them back from that line.
STATE_REAL = {
    "state_min_fits": 20,       # repeat fits for a (window, member) or pooled window state
    "stop_min_pooled": 60,      # pooled repeat fits before an excluded window counts (R10-M2)
    "v1_min": 20,               # held-out fits per (window, member) stratum
    "v1_rms": 0.03,             # rms of stratum medians (log)
    "v2_min": 50,               # held-out fits per (member, size class) group (R10-M1)
    "v2_tol": 1.03,             # |b - 1| x max |log S| at most log 1.03
    "size_cuts": [1.0, 10.0],   # size classes by cell median CPU seconds
    "filler_target": 20,        # repeatable fits per member in top-up and block-tail windows
    "filler_max_est_s": 2.0,    # filler cells: light k = 1 grid cells estimated at most 2 s
    "topup_reserve_h": 0.5,     # top-up reserve added to the single projection (R10-m10)
    "huber_cut": 1.5, "sweeps": 200, "reweight_every": 10,
}
STATE_DRY = {**STATE_REAL, "state_min_fits": 4, "stop_min_pooled": 12, "v1_min": 4,
             "v1_rms": 0.15, "v2_min": 10, "v2_tol": 1.15, "size_cuts": [0.05, 0.2],
             "filler_target": 4, "filler_max_est_s": 1.0, "topup_reserve_h": 0.0}
STATE_KEYS = tuple(STATE_REAL)


def window_status(progress: list[dict]) -> dict[int, str]:
    return {e["window"]: e["status"] for e in progress if e.get("ev") == "window_close"}


def half_of(cell: str) -> int:
    """Parity of the first byte of SHA-256 of the cell key (V1 and the slope check)."""
    return hashlib.sha256(cell.encode()).digest()[0] % 2


# ------------------------------------------------------------------------------------------
# Records -> repeat records
# ------------------------------------------------------------------------------------------


def repeat_records(records: list[dict], windows: set[int]) -> list[dict]:
    """k = 1 grid records (fillers included) of the given windows, in cells seen in 2+ of them."""
    rs = [r for r in records if r.get("threads", 1) == 1 and r["window"] in windows
          and r["cpu_s"] > 0]
    seen: dict[str, set[int]] = defaultdict(set)
    for r in rs:
        seen[r["cell"]].add(r["window"])
    return [r for r in rs if len(seen[r["cell"]]) >= 2]


def _components(rs: list[dict], key) -> dict[int, int]:
    """Window -> component id, windows linked by shared cells of records selected by ``key``."""
    parent: dict[int, int] = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    first: dict[str, int] = {}
    for r in rs:
        if not key(r):
            continue
        w = r["window"]
        find(w)
        c = r["cell"]
        if c in first:
            ra, rb = find(first[c]), find(w)
            if ra != rb:
                parent[ra] = rb
        else:
            first[c] = w
    return {w: find(w) for w in parent}


def _main_component(rs: list[dict], key) -> set[int]:
    comp = _components(rs, key)
    size: dict[int, int] = defaultdict(int)
    for r in rs:
        if key(r) and r["window"] in comp:
            size[comp[r["window"]]] += 1
    if not size:
        return set()
    best = max(sorted(size), key=lambda c: size[c])
    return {w for w, c in comp.items() if c == best}


# ------------------------------------------------------------------------------------------
# Fit
# ------------------------------------------------------------------------------------------


def _alt_means(y, cell, grp, n_cell, n_grp, cfg):
    theta = np.bincount(cell, y, n_cell) / np.maximum(np.bincount(cell, None, n_cell), 1)
    sigma = np.zeros(n_grp)
    w = np.ones_like(y)
    scale = 0.0
    for sweep in range(cfg["sweeps"]):
        if sweep and sweep % cfg["reweight_every"] == 0:
            r = y - theta[cell] - sigma[grp]
            scale = 1.4826 * float(np.median(np.abs(r - np.median(r))))
            a = np.abs(r)
            w = np.where(a <= cfg["huber_cut"] * scale, 1.0,
                         cfg["huber_cut"] * scale / np.maximum(a, 1e-300)) if scale > 0 else \
                np.ones_like(y)
        theta = np.bincount(cell, w * (y - sigma[grp]), n_cell) / np.maximum(
            np.bincount(cell, w, n_cell), 1e-300)
        sigma = np.bincount(grp, w * (y - theta[cell]), n_grp) / np.maximum(
            np.bincount(grp, w, n_grp), 1e-300)
    r = y - theta[cell] - sigma[grp]
    scale = 1.4826 * float(np.median(np.abs(r - np.median(r)))) if len(r) else 0.0
    wsum = np.bincount(grp, w, n_grp)
    return sigma, wsum, scale, r


def _fit_groups(rs: list[dict], group_key, cfg):
    cells = sorted({r["cell"] for r in rs})
    ci = {c: i for i, c in enumerate(cells)}
    groups = sorted({group_key(r) for r in rs}, key=str)
    gi = {g: i for i, g in enumerate(groups)}
    y = np.log(np.array([r["cpu_s"] for r in rs], float))
    cell = np.array([ci[r["cell"]] for r in rs], int)
    grp = np.array([gi[group_key(r)] for r in rs], int)
    sigma, wsum, scale, r = _alt_means(y, cell, grp, len(cells), len(groups), cfg)
    n = np.bincount(grp, None, len(groups))

    def own_scale(i: int) -> float:
        # R10-M2: a noisy window must not look certain, so a group's se uses the larger of
        # the global residual scale and the group's own (1.4826 x MAD of its residuals).
        ri = r[grp == i]
        own = 1.4826 * float(np.median(np.abs(ri - np.median(ri)))) if len(ri) > 1 else 0.0
        return max(scale, own)

    return {g: {"sigma": float(sigma[i]), "n": int(n[i]),
                "se": float(own_scale(i) / math.sqrt(wsum[i])) if wsum[i] > 0
                else float("inf")}
            for g, i in gi.items()}, scale


def fit_state(records: list[dict], windows: set[int], cfg: dict) -> dict:
    """The state table of ``windows`` (pass windows) from grid ``records``.

    Returns ``table`` {window: {member: S}}, ``source`` {window: {member: 'member'|'pooled'}},
    ``se`` {window: {member: se of log S}}, ``pooled`` {window: {S, se, n}}, ``n`` {window:
    {member: repeat fits}}, ``not_estimable`` [windows], ``anchor`` {member: sigma}, ``scale``."""
    rs = repeat_records(records, windows)
    main = _main_component(rs, lambda r: True)
    rs = [r for r in rs if r["window"] in main]
    k = cfg["state_min_fits"]
    out = {"table": {}, "source": {}, "se": {}, "pooled": {}, "n": {}, "anchor": {},
           "not_estimable": sorted(w for w in windows if w not in main), "scale": None,
           "disconnected": sorted(w for w in windows if w not in main), "records": len(rs)}
    if not rs:
        out["not_estimable"] = out["disconnected"] = sorted(windows)
        return out
    pooled, scale = _fit_groups(rs, lambda r: r["window"], cfg)
    member, _ = _fit_groups(rs, lambda r: (r["window"], r["member"]), cfg)
    out["scale"] = scale
    p_ok = [w for w, v in pooled.items() if v["n"] >= k]
    p_anchor = float(np.median([pooled[w]["sigma"] for w in p_ok])) if p_ok else 0.0
    for w, v in pooled.items():
        out["pooled"][w] = {"S": math.exp(v["sigma"] - p_anchor), "se": v["se"], "n": v["n"]}
    m_main = {m: _main_component(rs, lambda r, m=m: r["member"] == m) for m in MEMBERS}
    ok = {m: [w for (w, mm), v in member.items() if mm == m and v["n"] >= k and w in m_main[m]]
          for m in MEMBERS}
    for m in MEMBERS:
        out["anchor"][m] = (float(np.median([member[(w, m)]["sigma"] for w in ok[m]]))
                            if ok[m] else None)
    for w in sorted(main):
        nw = {m: member.get((w, m), {"n": 0})["n"] for m in MEMBERS}
        out["n"][w] = nw
        tab, src, se = {}, {}, {}
        for m in MEMBERS:
            if w in ok[m]:
                tab[m] = math.exp(member[(w, m)]["sigma"] - out["anchor"][m])
                src[m], se[m] = "member", member[(w, m)]["se"]
            elif pooled[w]["n"] >= k:
                tab[m] = out["pooled"][w]["S"]
                src[m], se[m] = "pooled", pooled[w]["se"]
        if len(tab) == len(MEMBERS):
            out["table"][w], out["source"][w], out["se"][w] = tab, src, se
        else:
            out["not_estimable"].append(w)
    out["not_estimable"] = sorted(set(out["not_estimable"]))
    return out


def reanchor(state: dict, retained: list[int]) -> dict:
    """Re-anchor S on the median over retained windows (a per-member constant)."""
    if not retained:
        return state
    tab = state["table"]
    shift = {m: float(np.median([math.log(tab[w][m]) for w in retained])) for m in MEMBERS}
    state = dict(state)
    state["table"] = {w: {m: math.exp(math.log(v[m]) - shift[m]) for m in MEMBERS}
                      for w, v in tab.items()}
    state["reanchor_log_shift"] = shift
    return state


def in_band(row: dict, cfg: dict) -> bool:
    med, mb = cfg["median_band"], cfg["member_band"]
    s = [row[m] for m in MEMBERS]
    return 1 / med <= float(np.median(s)) <= med and all(1 / mb <= v <= mb for v in s)


def certain_exclusion(state: dict, w: int, cfg: dict) -> bool:
    """R10-M2: an excluded window counts toward the stop only on 60+ pooled repeat fits, or when
    its estimate lies beyond the band by at least one se."""
    if sum(state["n"].get(w, {}).values()) >= cfg["stop_min_pooled"]:
        return True
    row, se = state["table"][w], state["se"][w]
    lm = abs(math.log(float(np.median([row[m] for m in MEMBERS]))))
    if lm - math.log(cfg["median_band"]) >= state["pooled"][w]["se"]:
        return True
    return any(abs(math.log(row[m])) - math.log(cfg["member_band"]) >= se[m] for m in MEMBERS)


def classify(state: dict, cfg: dict, windows: list[int]) -> dict:
    """Excluded (band), certain exclusions (M2) and not-estimable windows among ``windows``."""
    est = [w for w in windows if w in state["table"]]
    excl = [w for w in est if not in_band(state["table"][w], cfg)]
    return {"estimable": est, "excluded": excl,
            "counted_excluded": [w for w in excl if certain_exclusion(state, w, cfg)],
            "not_estimable": [w for w in windows if w not in state["table"]]}


def table_sha256(table: dict) -> str:
    body = {str(w): {m: round(v[m], 12) for m in MEMBERS} for w, v in sorted(table.items())}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


# ------------------------------------------------------------------------------------------
# Validity: V1 (held-out strata) and the slope check (R10-M1), with mutation controls
# ------------------------------------------------------------------------------------------


def _held_out(records, windows, cfg, direction):
    rs = repeat_records(records, windows)
    est = [r for r in rs if half_of(r["cell"]) == direction]
    held = [r for r in rs if half_of(r["cell"]) != direction]
    st = fit_state(est, windows, cfg)
    held = [r for r in held if r["window"] in st["table"]]
    by_cell: dict[str, list[dict]] = defaultdict(list)
    for r in held:
        by_cell[r["cell"]].append(r)
    out = []
    for lst in by_cell.values():
        if len({r["window"] for r in lst}) < 2:
            continue
        for r in lst:
            out.append((r, math.log(st["table"][r["window"]][r["member"]])))
    return out


def _cell_centred(pairs, value):
    by_cell: dict[str, list[float]] = defaultdict(list)
    for r, ls in pairs:
        by_cell[r["cell"]].append(value(r, ls))
    mean = {c: sum(v) / len(v) for c, v in by_cell.items()}
    return [value(r, ls) - mean[r["cell"]] for r, ls in pairs]


def v1(records, windows, cfg, invert=False) -> dict:
    sign = -1.0 if invert else 1.0
    dirs = []
    for d in (0, 1):
        pairs = _held_out(records, windows, cfg, d)
        res = _cell_centred(pairs, lambda r, ls: math.log(r["cpu_s"]) - sign * ls)
        strata: dict[tuple, list[float]] = defaultdict(list)
        for (r, _), e in zip(pairs, res):
            strata[(r["window"], r["member"])].append(e)
        q = {k: float(np.median(v)) for k, v in strata.items() if len(v) >= cfg["v1_min"]}
        rms = math.sqrt(sum(v * v for v in q.values()) / len(q)) if q else None
        worst = max((abs(v) for v in q.values()), default=None)
        dirs.append({"direction": d, "strata": len(q), "rms": rms, "max_abs": worst,
                     "strata_medians": {f"{w}|{m}": round(v, 5) for (w, m), v in sorted(
                         q.items(), key=lambda kv: (kv[0][0], kv[0][1]))}})
    evaluable = all(x["strata"] > 0 for x in dirs)
    ok = evaluable and all(x["rms"] <= cfg["v1_rms"] and x["max_abs"] <= math.log(
        cfg["median_band"]) for x in dirs)
    return {"pass": ok, "evaluable": evaluable, "inverted": invert, "directions": dirs,
            "threshold": {"rms": cfg["v1_rms"], "band": cfg["median_band"],
                          "min_fits": cfg["v1_min"]}}


def size_class(cpu: float, cuts) -> int:
    return 0 if cpu < cuts[0] else 1 if cpu <= cuts[1] else 2


def _huber_slope(x: np.ndarray, y: np.ndarray, cut: float) -> float:
    b = float(x @ y / (x @ x)) if x @ x > 0 else float("nan")
    for _ in range(20):
        r = y - b * x
        s = 1.4826 * float(np.median(np.abs(r - np.median(r))))
        if s <= 0:
            break
        w = np.where(np.abs(r) <= cut * s, 1.0, cut * s / np.maximum(np.abs(r), 1e-300))
        den = float((w * x) @ x)
        if den <= 0:
            break
        b = float((w * x) @ y / den)
    return b


def slope_check(records, windows, cfg, table, retained, unadjusted_class=None) -> dict:
    """R10-M1: per (member, size class), both directions pooled, the Huber slope ``b`` of the
    cell-centred raw held-out log CPU on the cell-centred held-out log S. Fails a group with
    ``v2_min`` or more fits when ``|b - c| x max over retained windows |log S(w, m)|`` exceeds
    log ``v2_tol``; ``c`` is 1, or 0 for the class left unadjusted by the mutation control."""
    rs = repeat_records(records, windows)
    by_cell: dict[str, list[float]] = defaultdict(list)
    for r in rs:
        by_cell[r["cell"]].append(r["cpu_s"])
    med = {c: float(np.median(v)) for c, v in by_cell.items()}
    reach = {m: max((abs(math.log(table[w][m])) for w in retained if w in table), default=0.0)
             for m in MEMBERS}
    groups: dict[tuple, list[tuple[float, float]]] = defaultdict(list)
    for d in (0, 1):
        pairs = _held_out(records, windows, cfg, d)
        ys = _cell_centred(pairs, lambda r, ls: math.log(r["cpu_s"]))
        xs = _cell_centred(pairs, lambda r, ls: ls)
        for (r, _), x, y in zip(pairs, xs, ys):
            groups[(r["member"], size_class(med[r["cell"]], cfg["size_cuts"]))].append((x, y))
    out, ok = [], True
    for (m, c), xy in sorted(groups.items()):
        x = np.array([a for a, _ in xy])
        y = np.array([b for _, b in xy])
        b = _huber_slope(x, y, cfg["huber_cut"])
        target = 0.0 if unadjusted_class == c else 1.0
        stat = abs(b - target) * reach[m] if math.isfinite(b) else float("inf")
        tested = len(xy) >= cfg["v2_min"]
        fail = tested and stat > math.log(cfg["v2_tol"])
        ok &= not fail
        out.append({"member": m, "class": c, "n": len(xy), "slope": b, "reach": reach[m],
                    "stat": stat, "tested": tested, "fail": fail,
                    "x_sd": float(np.std(x)) if len(x) else None})
    return {"pass": ok, "tested_groups": sum(g["tested"] for g in out), "groups": out,
            "unadjusted_class": unadjusted_class,
            "threshold": {"log_tol": math.log(cfg["v2_tol"]), "min_fits": cfg["v2_min"],
                          "size_cuts": cfg["size_cuts"]}}


def validity(records, windows, cfg, table, retained) -> dict:
    """V1, the slope check and their mutation controls (R10-M1), on grid records only."""
    a = v1(records, windows, cfg)
    b = slope_check(records, windows, cfg, table, retained)
    mut_v1 = v1(records, windows, cfg, invert=True)
    classes = sorted({g["class"] for g in b["groups"] if g["tested"]})
    mut_v2 = {c: slope_check(records, windows, cfg, table, retained, unadjusted_class=c)
              for c in classes}
    bound = 0.25 * math.log(cfg["median_band"])
    return {
        "v1": a, "slope": b,
        "mutation_v1_inverted": {"failed": not mut_v1["pass"], "detail": mut_v1},
        "mutation_slope_unadjusted": {str(c): {"failed": not v["pass"],
                                               "groups": [g for g in v["groups"]
                                                          if g["class"] == c]}
                                      for c, v in mut_v2.items()},
        "slope_power_note": (None if any(not v["pass"] for v in mut_v2.values()) else
                             "no unadjusted-class mutation failed: the run's state spread was "
                             "too small for the slope check to have power; a slope of 1.25 "
                             f"inside the band costs at most about {bound:.3f} in log "
                             "(about 2.4%), under a tenth of log 1.5"),
        "covers": ("k = 1 grid records of pass windows in cells measured in two or more "
                   "windows (light cells, triples at k = 1, filler fits, and the rare heavy "
                   "cell rerun after a crash or a top-up). Heavy grid cells measured once, "
                   "sealed-file fits and k = 2 or 4 fits are adjusted by assumption."),
    }
