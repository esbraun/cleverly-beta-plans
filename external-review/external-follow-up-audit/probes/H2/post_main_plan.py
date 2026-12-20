"""Post-fit manifest, admission and lease estimates. No estimator entry point."""
import math
import re

import post as p
import post_cells as pilot

GIB, CAP = p.h.GIB, p.h.CAP
PRICE_RAM = 31 * GIB
LABEL = pilot.label
SIZE = {c: (k * 1000, w) for c, k, w in (
    ("P", 10, 100), ("A", 30, 100), ("B", 100, 20), ("C", 100, 100),
    ("D", 300, 100), ("E", 100, 300), ("J", 300, 300), ("K", 1000, 300),
    ("N", 1000, 100), ("W", 100, 1000))}
COORD = {v: k for k, v in SIZE.items()}
# Axis index, then slope pair (if present) and anchor. J crosses both paths.
PATHS = {"A": [(0, "P")], "B": [(0, "P")], "C": [(0, "PA")],
         "D": [(0, "AC")], "E": [(1, "BC")], "N": [(0, "CD")],
         "W": [(1, "CE")], "J": [(0, "ACE"), (1, "BCD")], "K": [(0, "EJ")]}
SPECIAL = {"marginal_bounds", "missingness", "tipping_gamma", "simulate", "plot_repeats"}
GROUPS = {"R1": 2, "A0": 170, "Z0": 68, "A1a": 18, "A1b": 63, "A1c": 15,
          "M1": 64, "J1": 12, "R1x": 14, "N1": 26, "W1": 26}
BATCH = {name: [] for name in GROUPS}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def at(key, c):
    return (*key[:3], *SIZE[c])


def coord(key):
    return COORD[key[3:]]


def width(key):
    return key[4] + (48 if key[1] == "cat" else 0)


def floor_bytes(key):
    return 3 * GIB + max(GIB, 80 * key[3] * width(key))


def group(key):
    op, kind, level = key[:3]
    c = coord(key)
    if c == "P":
        return "R1" if level == "L1" and op == "refute" else "pilot"
    if level == "L0":
        return "A0" if c in "ABCDE" else "Z0"
    if op == "refute":
        return "R1x"
    if c in "ABC":
        return "A1a" if op in p.CORE else ("A1c" if op in SPECIAL else "A1b")
    if c in "DE":
        return "M1"
    return "J1" if op in p.CORE else c + "1"


def dependencies(key):
    if group(key) == "R1":
        return [("refute", key[1], "L1", 1000, 100)] + [
            (op, key[1], "L1", *SIZE["P"]) for op in p.CORE[:-1]]
    return list(dict.fromkeys(at(key, x) for _, path in PATHS.get(coord(key), [])
                              for x in path))


KEYS = {}
for c, size in SIZE.items():
    for level in ("L0", "L1"):
        for kind in (("num", "cat") if c == "P" else ("cat", "num")):
            if (kind == "cat" and c in "NW") or (kind == "num" and c in "JK"):
                continue
            for operation in (p.CORE if kind == "cat" else p.ALL):
                key = (operation, kind, level, *size)
                require(LABEL(key) not in KEYS, "duplicate key")
                require(all(k in pilot.SMOKE or LABEL(k) in KEYS for k in dependencies(key)),
                        ("dependency order", key))
                KEYS[LABEL(key)] = key
                if group(key) != "pilot":
                    BATCH[group(key)].append(key)
require(len(KEYS) == 544 and len(set(KEYS.values())) == 544, "manifest")
require(set(k for k in KEYS.values() if group(k) == "pilot") == set(pilot.PILOT), "pilot")
require(not set(KEYS.values()).intersection(pilot.SMOKE), "smoke mixed in")
require({name: len(keys) for name, keys in BATCH.items()} == GROUPS, "assignment partition")
POSITIONS = {key: (name, i) for name, keys in BATCH.items() for i, key in enumerate(keys, 1)}


def select(spec):
    """One-based inclusive contiguous slices. Never infer a restart from missing files."""
    answer = []
    for piece in spec.split(","):
        m = re.fullmatch(r"([A-Za-z0-9]+):([1-9][0-9]*)-([1-9][0-9]*)", piece)
        require(m and m[1] in BATCH, piece)
        name, lo, hi = m[1], int(m[2]), int(m[3])
        require(lo <= hi <= GROUPS[name], piece)
        answer.extend(BATCH[name][lo - 1:hi])
    require(len(set(answer)) == len(answer), "overlapping slices")
    require(answer == sorted(answer, key=lambda k: (list(GROUPS).index(group(k)),
                                                    POSITIONS[k][1])), "order")
    require(not any(group(k) == "R1" for k in answer) or all(group(k) == "R1" for k in answer),
            "dedicated R1 review")
    return answer


def cap(seconds, peak, total):
    require(math.isfinite(seconds) and seconds > 0 and peak > 0, "projection")
    return [name for name, condition in (("time", seconds >= CAP),
                                         ("rss", peak >= total - 3 * GIB)) if condition]


def r1(smoke, matches):
    require(len(matches) == 3, "R1 inputs")
    F = max(d["slowest"] for d in matches)
    V, r = smoke["preview"], smoke["tool"] / 60 / smoke["fit"]
    U = max(d["setup"] for d in matches)
    return dict(F=F, V=V, r=r, U=U, seconds=U + 4 * (10 * V + F * (1 + 60 * max(1, r))),
                peak=max(10 * smoke["peak"], *(d["peak"] for d in matches)))


def slope(x, y, field, axis):
    a, b = x[field], y[field]
    require(min(a, b) > 0, field)
    return max(0., math.log(b / a) / math.log(y["size"][axis] / x["size"][axis]))


def admission(key, read, total):
    """Requires complete, same-series predecessors. Never uses scheduling allowances."""
    deps = dependencies(key)
    require(deps, "pilot cannot be dispatched")
    if group(key) == "R1":
        paths = [r1(read(deps[0]), [read(k) for k in deps[1:]])]
    else:
        paths = []
        for axis, path in PATHS[coord(key)]:
            anchors = [at(key, x) for x in path]
            records = [read(k) for k in anchors]
            last = records[-1]
            power = 1. if len(path) == 1 else slope(*records[:2], "elapsed", axis)
            step = key[3 + axis] / anchors[-1][3 + axis]
            # Use exact integer ceiling for bytes, including the encoded-width step.
            m, d = ((width(key), width(anchors[-1])) if axis else (key[3], anchors[-1][3]))
            paths.append(dict(path=path, axis=axis, step=step, power=power,
                              seconds=last["elapsed"] * step**power,
                              peak=(last["peak"] * m + d - 1) // d))
    seconds = max(item["seconds"] for item in paths)
    peak = max(item["peak"] for item in paths)
    return dict(paths=paths, seconds=seconds, peak=peak, holds=cap(seconds, peak, total))


def route(key):
    """Prospective cost flag only. References are not observed in the frozen records."""
    op = key[0]
    if op in ("balance", "plot_balance"):
        return "balance_reference_unresolved"
    if op in ("nuisance_models", "plot_calibration", "assess", "diagnostics"):
        return "weight_reference_unresolved"
    if op in ("tipping_gamma", "sensitivity"):
        return "search_or_battery_unresolved"
    if op in ("robustness_value", "omitted"):
        return "robustness_solve_unresolved"
    if op in ("truncation_curve", "missingness"):
        return "targeting_solve_unresolved"
    if op in p.REFITS:
        return "replay_targeting_unresolved"
    if op == "plot_sensitivity":
        return "truncation_input_and_render_unresolved"
    if op == "plot_confounding":
        return "evalue_limit_curve_unresolved"
    return "pilot_fixture"


def price_review(key, read):
    """Check the whole predecessor set, even the non-anchor side of a slope."""
    deps = dependencies(key)
    dedicated = group(key) == "R1"
    if not dedicated and any(all(read(at(key, c)) is None for c in path)
                             for _, path in PATHS[coord(key)]):
        deps.append(at(key, "P"))  # same-order fallback source
    target = route(key)
    evidence = {}
    for k in deps:
        record = read(k)
        if record is not None:
            evidence[LABEL(k)] = record["pricing"]
    if dedicated:
        return dict(target=target, inputs=evidence, policy="R1")
    sources = list(evidence.values())
    reasons = set()
    if target != "pilot_fixture":
        reasons.add(target)
    if not sources:
        reasons.add("no measured source")
    for item in sources:
        if item["review_price"]:
            reasons.add("reader requests review")
        reasons.update(item["unpriced_reasons"])
        if item["fit_counts"] is None:
            reasons.add("fit counts or outputs disagree")
        if item["operation"]["regime"] is None:
            reasons.add("operation unresolved")
        if key[0] in p.PREP and not (item["preparation"] and item["preparation"]["regime"]):
            reasons.add("preparation unresolved")
        if item["prediction_only"]:
            reasons.add("prediction-only access")
        if item != sources[0]:
            reasons.add("predecessor work differs")
    policy = "unpriced_transition" if reasons else "standard"
    if key[0] == "plot_confounding" and sources:
        # One required and one optional 400-vertex curve. No other uncertainty
        # can use this allowance, even if the returned axes are identical.
        prep = sources[0]["preparation"]
        if (sources[0].get("curve_only") and len(sources[0]["unpriced_reasons"]) == 1
                and reasons == {target, *sources[0]["unpriced_reasons"], "operation unresolved"}
                and prep and prep["regime"]
                and prep["regime"]["observed"].get("returned") == "EValue"):
            policy = "two_curve_allowance"
    return dict(target=target, inputs=evidence, policy=policy, reasons=sorted(reasons))


def price_path(key, read, proxy, axis, path, review):
    # Missing same-batch anchors never enter a launch projection. Budget from P
    # only if no closer observed coordinate on this path is available.
    available = [at(key, c) for c in path if read(at(key, c)) is not None]
    anchor = available[-1] if available else at(key, "P")
    old = read(anchor)
    require(old is not None, "missing price anchor")
    # The records do not identify eligible members, redraw counts, or solver
    # passes. Charge the full cell budget until a separate review can bound it.
    if review["policy"] == "unpriced_transition":
        return dict(anchor=LABEL(anchor), basis="unpriced_transition", path=path,
                    source=old["digest"], reasons=review["reasons"], seconds=CAP)
    scale = max(1., key[3] / anchor[3]) * max(1., width(key) / width(anchor))
    pair = [read(at(key, c)) for c in path[:2]]
    usable = (len(pair) == 2 and all(pair) and anchor == at(key, path[-1]))
    F, T = old["fit"] * scale, (old["prep"] + old["tool"]) * scale
    basis = "linear"
    if usable:
        step = key[3 + axis] / anchor[3 + axis]
        F = old["fit"] * step**slope(*pair, "fit", axis)
        T = old["work"] * step**slope(*pair, "work", axis)
        basis = "local"
    ratio = proxy(anchor, key)
    if ratio is not None:
        F = old["fit"] * ratio
    if key[0] in p.REFITS:
        T = max(T, old["work"] / old["fit"] * F)
    adjustment = {}
    if review["policy"] == "two_curve_allowance":
        # Keep the old estimate solely as a floor. Never discount either size
        # factor or use a within-regime draw slope to reduce this allowance.
        fallback = scale * (old["prep"] + 2 * old["tool"])
        adjustment = dict(original_work=T, linear_scale=scale, fallback_work=fallback,
                          max_curves=2, vertices_each=400)
        T = max(T, fallback)
        basis = review["policy"]
    seconds = min(CAP, max(11., old["setup"]) + 1.5 * (F + T))
    return dict(anchor=LABEL(anchor), basis=basis, path=path, source=old["digest"],
                fit_proxy_ratio=ratio, projected_fit=F, projected_work=T, seconds=seconds,
                **adjustment)


def allowance(key, read, proxy, gate, review=None):
    if group(key) == "R1":
        return dict(seconds=gate["seconds"], basis="R1")
    if review is None:
        review = price_review(key, read)
    paths = [price_path(key, read, proxy, axis, path, review) for axis, path in PATHS[coord(key)]]
    return dict(seconds=max(d["seconds"] for d in paths), paths=paths, route=route(key))


def lease(times, t, other=0):
    require(math.isfinite(t) and t >= 8, "checkpoint allowance")
    if not times:
        return dict(hours=0, keys=0)
    # Hold and blocked decisions also need a durable checkpoint.
    m, S = len(times) + other, sum(times)
    start = 300 + 120 + S - times[-1] + (m - 1) * t + 3500
    hours = max(1 + math.ceil((S + m * t) / 3600), math.ceil(start / 3600))
    return dict(hours=hours, keys=len(times), decisions=m, seconds=S,
                last_start=start, split=hours > 12)
