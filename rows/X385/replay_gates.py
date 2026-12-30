"""Inventory at 3447345d. Only declarations, data generators and recorded results."""

import csv
import re
import sys
from collections import defaultdict
from importlib import import_module
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "replay_gates.csv"


def constant(y, keep, levels):
    if not keep.any():
        return False
    v = y[keep]
    tol = 8 * np.finfo(float).eps * np.abs(v).max()
    if np.ptp(v) <= tol:
        return False  # already constant on the whole support
    for a in levels:
        x = a[keep]
        for b in np.unique(x):
            if np.ptp(v[x == b]) <= tol:
                return True
    return False


def save(tag, key, counts):
    with (HERE / (tag + ".part")).open("a", newline="") as f:
        csv.writer(f, lineterminator="\n").writerow([*key, *counts])


def frame_mask(f, kind):
    if isinstance(f, tuple):
        f = f[0]
    if kind in ("pd", "det", "stoch"):
        a, y = (f[c].to_numpy() for c in ("A", "Y"))
        k = np.isfinite(y)
        if kind == "det":
            k &= a == (f["W"].to_numpy() != 1)
        elif kind == "pd":
            return [constant(y, k & (a == (f["W1"].to_numpy() > 0)), [a]), constant(y, k, [a])]
        return [constant(y, k, [a])]
    a, b, l = (f[c].to_numpy() for c in ("A1", "A2", "L2"))
    if kind.startswith("cat"):
        y = f["Y"].to_numpy()
        high = np.where(l == 1, "high", "low")
        k = np.isfinite(y)
        support = [(a == "standard") & (b == high)]
        if kind == "cat_reverse":
            support.append((a == "standard") & (b == np.where(l == 1, "low", "high")))
        if kind in ("cat_mix", "cat_joint"):
            support.extend([k, a == "high", b == high])
        return [constant(y, k & s, [a, b]) for s in support]
    k = np.ones(len(f), bool)
    for c in ("C1", "C2"):
        if c in f:
            k &= f[c].to_numpy() == 1
    if "Y1" in f:
        k &= f["Y1"].to_numpy() == 0
    if "D1" in f:
        k &= (f["R1"].to_numpy() == 0) & (f["D1"].to_numpy() == 0)
    mask = k & (a == (0 if kind in ("six", "end") else 1)) & (b == (l > 0))
    cols = ["R2", "D2"] if "R2" in f else ["Y2" if "Y2" in f else "Y"]
    hits = []
    for c in cols:
        y = f[c].to_numpy()
        hits.append(constant(y, mask & np.isfinite(y), [b]))
        if kind == "six":
            z = k & (a == f["W"].to_numpy()) & (b == 1 - l)
            hits.append(constant(y, z & np.isfinite(y), [a, b]))
    return hits


def tally(index, group, pairs):
    counts = defaultdict(int)
    sizes = defaultdict(int)
    for cells, f, kind in pairs:
        flags = frame_mask(f, kind)
        for cell in cells:
            key = (index, group, cell)
            hit = any(flags)
            if kind == "pd":
                hit = flags[int("_s__" in cell)]
            elif "death" in cell:
                hit = flags[-1]
            elif "relapse" in cell or "reversed_rule" in cell:
                hit = flags[-1] if "reversed_rule" in cell else flags[0]
            elif kind == "cat_reverse":
                hit = flags[0]
            elif kind == "cat_mix":
                hit = (
                    flags[2]
                    if "taper" in cell
                    else flags[3]
                    if "policy_then_rule" in cell
                    else flags[1]
                )
            counts[key] += int(hit)
            sizes[key] += 1
    for k in counts:
        save("known", k, [sizes[k], counts[k]])


def known(i, r):
    m, p = r.runner(), r.properties()
    primary = {43: "det", 113: "stoch", 121: "cat", 140: "cat", 122: "cat_mix", 237: "cat_joint"}
    if i not in (173, 176, 234, 235):
        for scenario, names in r.scenarios.items():
            if i == 132:
                continue
            tally(
                i,
                scenario,
                (
                    (
                        names,
                        m.draw_scenario(scenario, r.n_of(scenario), j)[0],
                        primary.get(i, "long"),
                    )
                    for j in range(r.replicates)
                ),
            )
    if i in (43, 113):
        tally(
            i,
            "property",
            (
                (p._cells_of(k), p._draw(k[0]), primary[i])
                for k in p._payloads()
                if k[0][0] != "static_reduction"
            ),
        )
    if i in (173, 176):
        tally(
            i,
            "property",
            (
                (p.cells_of(k), p._draw(k), "pd")
                for k in p.payloads(None)
                if p.SCENES[k[0]].law == "pd" and "known" in str(p.cells_of(k))
            ),
        )
    if i in (234, 235, 237):
        from tests.studies import band_t_reference_properties as bt

        labels = {
            "categorical_ltmle": "cat",
            "categorical_ltmle_crossfit": "cat",
            "categorical_ltmle_n8000": "cat",
            "six_regimens": "six",
            "static_and_stochastic_ltmle": "cat_joint",
            "deterministic_regimes": "det",
            "stochastic_regimes": "stoch",
            "survival_crossfit": "long",
            "competing_crossfit": "long",
            "weighted_ltmle": "long",
            "weighted_ltmle_crossfit": "long",
            "ltmle_crossfit": "long",
        }
        q = p if i == 234 else bt
        keys = p._payloads() if i == 234 else bt.payloads(declaration=m.DECLARATION)
        for label, kind in labels.items():
            tally(
                i,
                "property",
                ((q._cells_of(k), q._draw(k), kind) for k in keys if k[0][0] == label),
            )
    if i in (121, 140):
        from tests.studies import categorical_longitudinal_properties as cp

        tally(
            i,
            "property",
            (
                (
                    cp._cells_of(k),
                    cp._draw(k),
                    "cat_reverse" if k[2] == "rule_necessity" else "cat",
                )
                for k in cp._payloads(r, i == 140)
                if k[2] != "categorical_probability_necessity"
            ),
        )
    if i in (119, 138, 141, 142, 144, 145):
        if i in (144, 145):
            from tests.studies import ltmle_competing_properties as cp

            keys = cp._payloads(r)
            cells = lambda k: cp._cells_of(k, i == 144)
        else:
            cp = p
            keys = p._payloads()
            cells = p._cells_of
        tally(
            i,
            "property",
            (
                (cells(k), cp._draw_replication(k[0]), "end" if i in (119, 138) else "long")
                for k in keys
                if any("dynamic" in c or "simultaneous" in c for c in cells(k))
            ),
        )
    if i in (122, 132):
        tally(
            i,
            "property",
            (
                (
                    p._cells_of(k),
                    p._draw(k),
                    "six"
                    if k[0] == "band" and i == 132
                    else "cat_mix"
                    if i == 122 or k[1][-1] == "policy"
                    else "end",
                )
                for k in p._payloads(None)
                if k[0] == "band"
                or (i == 122 and k[1][-1] not in ("survival_policy", "policy_msm"))
            ),
        )


def records():
    from tests.studies.evidence.registry import registered

    result = registered()
    assert len(result) == 248 and result[148].slug == "longitudinal-repeated-sdr"
    return result


def hazard_flags(i, label, f):
    data = {c: f[c].to_numpy() for c in f}
    flags = {}
    if i == 89:
        a = data["A"]
        for h in range(1, 6):
            y = data[f"Y{h}"]
            flags["up", h] = constant(y, (a > 0) & np.isfinite(y), [a])
        return flags
    if i == 87:
        a = data["A"]
        for h in range(1, 6):
            y = ((data["time"] == h) & (data["event"] == 1)).astype(float)
            flags["shift", h] = constant(y, (a > 0) & (data["time"] >= h), [a])
        return flags
    levels = []
    rule = np.ones(len(f), bool)
    stay = rule.copy()
    for h in range(1, 6):
        if "Y" + str(h) not in data:
            break
        a, y = data[f"A{h}"], data[f"Y{h}"]
        levels.append(a)
        live = np.isfinite(y)
        flags["policy", h] = constant(y, live, levels)
        if label in ("four", "onestep"):
            continue
        if i == 88:
            rule &= a == (data["W2"] >= 2)
            stay &= a == levels[0]
            flags["stay", h] = constant(y, live & stay, levels)
        else:
            rule &= a == (data["W1" if h == 1 else f"L{h}"] == 1)
        flags["rule", h] = constant(y, live & rule, levels)
    return flags


def hazard(i, r):
    m, p = r.runner(), r.properties()

    def active(label):
        return (
            label != "msm" and (i != 87 or label == "levels") and (i != 89 or label == "three_arm")
        )

    def collect(group, stream):
        totals = defaultdict(int)
        ids = defaultdict(list)
        for label, j, cells, f in stream:
            flags = hazard_flags(i, label, f)
            last = max(t for _, t in flags)
            for c in cells:
                joint = c.startswith("simultaneous_coverage/")
                t = re.search(r"@ t=(\d+)", c)
                h = int(t[1]) if t else last
                plan = (
                    "shift"
                    if i == 87
                    else next((a for a in ("rule", "stay", "policy") if a in c), None)
                )
                if i in (88, 89, 90):
                    joint = True  # A held member loses the whole fit.
                if not joint and not plan:
                    continue
                totals[c] += 1
                if any(flags.values()) if joint else flags.get((plan, h), False):
                    ids[c].append(j)
        for c, n in totals.items():
            save("events", (i, group, c), [n, len(ids[c]), " ".join(map(str, ids[c]))])

    for s, names in r.scenarios.items():
        if active(s):
            collect(
                s,
                ((s, j, names, m.draw_scenario(s, r.n_of(s), j)[0]) for j in range(r.replicates)),
            )
    for spec in p.FIT_SETS:
        if active(spec[-1]):
            collect(
                "property",
                (
                    (k[0][-1], k[0][3], p.cells_of(k), p._draw(k))
                    for k in p._payloads((spec,), None)
                ),
            )


def extras(i, r):
    m, p = r.runner(), r.properties()
    if i == 14:
        tally(
            i,
            "property",
            (
                (p._cells_of(k), p._draw(k), "long")
                for k in p._payloads(None)
                if any("dynamic" in c or "simultaneous" in c for c in p._cells_of(k))
            ),
        )
    if i in (120, 139):
        from tests.studies import weighted_longitudinal_properties_common as w

        calls = ((r, i == 139, k) for k in w._payloads(r))
        tally(
            i,
            "property",
            (
                (w._cells_of(k), w._draw(k), "end")
                for k in calls
                if any("dynamic" in c for c in w._cells_of(k))
            ),
        )
    if i in (20, 132):
        for s, names in r.scenarios.items():
            if not s.startswith(("law_d", "sdr_end", "sdr_survival", "sdr_policy")):
                continue
            kind = "end" if i == 20 else "cat_mix" if s == "sdr_policy" else "long"
            tally(
                i,
                s,
                ((names, m.draw_scenario(s, r.n_of(s), j)[0], kind) for j in range(r.replicates)),
            )
        if i == 20:
            for name in ("band_d", "calibration_d"):
                tally(
                    i,
                    "property",
                    (
                        (p.cells_of(k), p.draw(k), "end")
                        for k in ((name, j, 0) for j in range(p.FIT_SETS[name][-1]))
                    ),
                )
    if i == 169:
        counts = defaultdict(int)
        for k in p.payloads([t for t in p.FIT_SETS if t[-1] == "three_arm"], None):
            f = p.draw_key(k)
            a = f.A.to_numpy()
            y = f.Y3.to_numpy()
            live = np.isfinite(y)
            for c in p.cells_of(k):
                support = live & (a == p.rule_arm(f.W1)) if "rule" in c else live
                counts[c] += int(constant(y, support, [a]))
        for c, x in counts.items():
            save("events", (i, "property", c), [k[0][5], x])
    if i == 181:

        def flag(f):
            a, b, y = (f[c].to_numpy() for c in ("A1", "A2", "Y"))
            d1, d2 = p.law.RULES["d"]
            mask = (a == d1(f.W.to_numpy())) & (b == d2(f.W.to_numpy(), f.L1.to_numpy()))
            return constant(y, mask & np.isfinite(y), [a, b])

        for s, names in r.scenarios.items():
            hits = sum(flag(m.draw_scenario(s, r.n_of(s), j)[0]) for j in range(r.replicates))
            for c in names:
                save("events", (i, s, c), [r.replicates, hits])
        counts = defaultdict(int)
        for k in p._payloads(r, m.PROPERTY_REPLICATES):
            hit = flag(p._draw(k))
            for c in p._cells_of(k):
                counts[c] += int(hit)
        for c, x in counts.items():
            save("events", (i, "property", c), [m.PROPERTY_REPLICATES, x])


def long_flags(spec, seed, names):
    K, m, n = spec.K, spec.m, spec.n
    changing = set(names) - {"", "never", "always", "low", "high", "switch"}
    if not changing:
        return set()
    size = min(n, 1024 if changing.intersection({"respond", "reversed", "lagged"}) else 128)
    while True:
        w, arms, covs, live, y = prefix(K, m, spec.law, n, seed, size)
        unresolved = False
        hits = set()
        for name in changing:
            k = live.copy()
            choices = [range(m)] * K
            if name in ("respond", "reversed", "lagged"):
                for t, a in enumerate(arms):
                    source = t - int(t > 0 and name == "lagged")
                    on = w >= 2 if source == 0 else covs[source] == 1
                    k &= a == ((m - 1) * (on ^ (name == "reversed")))
                choices = [(0, m - 1)] * K
            elif name in ("coinlast", "mixlast"):
                k &= arms[-1] == 0
                choices[-1] = (0,)
            elif name == "taper":
                k &= arms[0] == m - 1
                choices[0] = (m - 1,)
            else:
                assert name in (
                    "mix",
                    "coin",
                    "uniform",
                    "mix_reversed",
                    "mix_node1",
                    "mix_norot",
                    "mix_noprev",
                ), name
            # A witnessed zero and one in each possible level suffice for the full draw.
            z = y[k]
            if size == n and (not z.any() or z.all()):
                continue
            for a, levels in zip(arms, choices):
                x = a[k]
                seen = np.bincount(2 * x + z, minlength=2 * m).reshape(m, 2)
                for level in levels:
                    u, v = seen[level]
                    if not u or not v:
                        unresolved = True
                        if u or v:
                            hits.add(name)
        if not unresolved or size == n:
            return hits
        size = min(n, size * 4)


def horizon(i, r):
    from tests.studies import long_horizon_properties as shared
    from tests.studies.evidence.seeds import replicate_seed

    m, p = r.runner(), r.properties()
    tag = p.TAG
    for spec in sorted(shared.fit_sets(tag), key=lambda t: t.family != "simultaneous_coverage"):
        family = spec.family
        arms = spec.arms
        if any(a.config.msm for a in arms):
            continue
        plans = set()
        for arm in arms:
            plans.update(arm.plans if arm.joint else (arm.config.first, arm.config.second))
        total = p.REPLICATES[family]
        keys = ((tag, spec.name, j, total, spec.n) for j in range(total))
        cells = shared.cells_of((tag, spec.name, 0, total, spec.n))
        ids = []
        for key in keys:
            if long_flags(spec, shared.seed_of(key), plans):
                ids.append(key[2])
        for cell in cells:
            save("horizon", (i, "property", cell), [total, len(ids), " ".join(map(str, ids))])
    for s in m.SCENARIOS:
        if s.msm:
            continue
        names = r.scenarios[s.name]
        counts = defaultdict(int)
        for j in range(r.replicates):
            hit = long_flags(s, replicate_seed(r, s.name, j), s.plans)
            for c in names:
                counts[c] += int(any(x in re.split(r"\[|\]| vs ", c) for x in hit))
        for c, x in counts.items():
            save("horizon", (i, s.name, c), [r.replicates, x])


def more(i, r):
    m, p = r.runner(), r.properties()

    def stream():
        for s, names in r.scenarios.items():
            if i == 240 or (i == 82 and s == "hazard_held_baseline"):
                continue
            if i == 123 and s != "mtp_categorical" or i == 124 and s != "point_vector_categorical":
                continue
            if i == 197 and s.endswith("ice"):
                continue
            for j in range(r.replicates):
                yield s, names, m.draw_scenario(s, r.n_of(s), j)[0]
        if i == 197:
            for name, (law, n, b) in p.FIT_SETS.items():
                if name not in ("calibration_g", "calibration_d2"):
                    continue
                cells = [
                    c
                    for c in p._cells_of((name, 0))
                    if ("rule" in c or "policy" in c) and "ice_" not in c
                ]
                for j in range(b):
                    yield "property", cells, p._draw_key((name, j))
        if i == 82:
            for key in p._keys(None):
                if "tv_rule" in key[1]:
                    yield "property", p._cells_of(key), p._draw(key)
        if i in (171, 123, 240):
            for key in p.payloads(None) if i == 240 else p._payloads(None):
                cells = p._cells_of(key)
                if i == 123 and not any(
                    "categorical_mtp" in c or "vector_node" in c for c in cells
                ):
                    continue
                if i == 240 and not any("policy" in c and "reported" not in c for c in cells):
                    continue
                yield "property", cells, p._draw(key)

    totals = defaultdict(int)
    counts = defaultdict(int)
    for group, cells, f in stream():
        cells = tuple(cells)
        x = {c: f[c].to_numpy() for c in f}
        if i == 171:
            dose = "D" in x
            a = x["D" if dose else "A"]
            keep = a < max(m.DOSE_LAW.levels) if dose else np.ones(len(a), bool)
            flags = {}
            for h in range(1, 6):
                y = x[f"Y{h}"]
                keep &= np.isfinite(y)
                flags[h] = constant(y, keep, [a])
                keep &= y == 0
        if i == 240:
            y = x["Y3"]
            flagged = constant(y, np.isfinite(y) & (x["Y1"] == 0) & (x["Y2"] == 0), [x["A"]])
        if i == 82:
            y = x["R2"]
            live = (x["A1"] == 1) & (x["A2"] == x["L2"]) & (x["D2"] == 0) & np.isfinite(y)
            flagged = constant(y, live, [x["A2"]])
        if i == 197:
            y = x["Y"]
            levels = [x[c] for c in ("A1", "A2", "A3") if c in x]
            live = np.isfinite(y)
            rule = live.copy()
            for t, a in enumerate(levels, 1):
                rule &= a == (x["V"] if "V" in x else t * x[f"L{t}"])
            flagged = constant(y, rule, levels)
            policy = constant(y, live & (levels[0] == 1), levels)
        if i in (123, 124):
            y = x["Y"]
            live = np.isfinite(y)
            if "A1a" in x:
                levels = [2 * x[f"A{h}a"] + x[f"A{h}b"] for h in (1, 2)]
                flagged = constant(y, live & (levels[0] != 3) & (levels[1] != 3), levels)
            else:
                a, b = x["A1"], x["A2"]
                if i == 123:
                    flagged = constant(y, live & (a != 5) & (b != 5), [a, b])
                    gated = constant(y, live & ((b != 5) | (x["L2"] != 1)), [a, b])
                else:
                    flagged = constant(y, live & (b == 0), [2 * a + b])
                    gated = constant(y, live & (a == 1), [2 * a + b])
        for cell in cells:
            if i == 171:
                h = re.search(r"t=(\d+)", cell)
                hit = flags[int(h[1]) if h else 5]
            elif i == 197 and "policy" in cell:
                hit = policy
            elif i in (123, 124) and ("gated" in cell or "a1 on" in cell):
                hit = gated
            else:
                hit = flagged
            totals[group, cell] += 1
            counts[group, cell] += int(hit)
    for (s, c), n in totals.items():
        save("more", (i, s, c), [n, counts[s, c]])


# Adapters are bound to the registered runner, including those that import a
# configuration from another module. The ordinal is checked at this revision.
RUNNERS = {
    5: "canonical_stratified_incremental_msm",
    14: "clustered_crossfit_ltmle",
    15: "few_cluster_crossfit_ltmle",
    20: "longitudinal_repeated_crossfit",
    43: "canonical_deterministic_regimes",
    44: "learned_rule_cvtmle",
    45: "learned_rule_cvtmle_boundary",
    46: "learned_rule_fold_covariance",
    47: "learned_rule_compositions",
    48: "learned_rule_split_mean",
    49: "learned_rule_learners",
    50: "learned_rule_strata",
    51: "learned_rule_stacked",
    52: "learned_rule_in_sample",
    53: "learned_rule_contrast",
    54: "learned_rule_arms",
    55: "learned_rule_optimal_value",
    56: "learned_rule_intermediate",
    57: "learned_rule_optimal_compositions",
    58: "learned_rule_optimal_regret",
    59: "learned_rule_contrast_comparators",
    60: "learned_regimen_ltmle",
    61: "learned_regimen_ltmle_three_node",
    62: "learned_regimen_ltmle_three_node_adaptive",
    67: "projection_thin_cells",
    69: "replicate_thin_projections",
    70: "working_model_few_events",
    80: "learned_rule_ep",
    81: "learned_rule_ep_declared",
    82: "eliminated_competing_events",
    86: "canonical_hazard_msm",
    87: "canonical_hazard_mtp",
    88: "canonical_hazard_multinode",
    89: "canonical_hazard_time_varying",
    90: "canonical_hazard_time_varying_multinode",
    98: "continuous_time_longitudinal",
    113: "canonical_stochastic_regimes",
    118: "canonical_incremental_interventions",
    119: "canonical_ltmle",
    120: "canonical_weighted_ltmle",
    121: "canonical_categorical_ltmle",
    122: "canonical_stochastic_categorical_ltmle",
    123: "canonical_longitudinal_mtp",
    124: "canonical_vector_mtp",
    132: "canonical_longitudinal_sdr",
    133: "canonical_longitudinal_incremental",
    134: "canonical_longitudinal_incremental_dropout",
    135: "canonical_categorical_incremental",
    136: "canonical_longitudinal_msm",
    137: "canonical_crossfit_longitudinal_msm",
    138: "canonical_ltmle_crossfit",
    139: "canonical_weighted_ltmle_crossfit",
    140: "canonical_categorical_ltmle_crossfit",
    141: "canonical_ltmle_survival",
    142: "canonical_ltmle_survival_crossfit",
    143: "deep_ltmle_stack",
    144: "canonical_ltmle_competing",
    145: "canonical_ltmle_competing_crossfit",
    146: "canonical_ltmle_repeated",
    147: "canonical_ipsi_repeated",
    148: "canonical_sdr_repeated",
    149: "canonical_long_horizon_ltmle",
    150: "canonical_long_horizon_categorical_ltmle",
    151: "canonical_long_horizon_sdr",
    158: "few_cluster_floor_ltmle",
    161: "few_cluster_arm_means_ltmle",
    169: "canonical_point_survival_curve",
    171: "canonical_point_survival_policies",
    173: "canonical_adaptive_iptw",
    176: "adaptive_iptw_repeats",
    181: "riesz_regimen",
    186: "canonical_in_sample_design_width",
    197: "canonical_sequential_baselines",
    220: "learned_rule_ovb_limits",
    234: "default_bands",
    235: "band_t_reference",
    237: "band_t_reference_stochastic",
    240: "canonical_option_ratio_trim_hazard",
}
FLOORS = {
    "few-cluster-point-estimands",
    "few-cluster-longitudinal-designs",
    "few-cluster-longitudinal-msm",
}
LEARN = {*range(44, 63), 80, 81, 186, 220}
TILTS = {5, 118, 133, 134, 135, 147}
WORKING = {67, 69, 70, 86, 136, 137}
EVIDENCE = "tests/studies/evidence/"


def primary(i, s, c):
    """Project the declared primary cells onto the plans they actually read."""
    if i in LEARN:
        if i == 59 and c in ("ey_known_regime[coin]", "ey_known_regime[offer]"):
            return True
        return i != 186 and "ey_known_regime" not in c and "ey_natural_course" not in c
    if i in TILTS:
        return "[natural course" not in c
    if i in WORKING:
        return i in (70, 86, 136, 137)
    if i == 20:
        return s == "law_m" or "treat_if_l2" in c
    if i in (14, 15, 119, 120, 138, 139, 141, 142, 158, 161):
        return "continue if" in c
    if i == 43:
        return "rule" in c
    if i in (82, 144, 145):
        return "continue_if_l2" in c
    if i == 87:
        return s == "levels" and "shift" in c
    if i == 89:
        return s == "three_arm"
    if i in (88, 90):
        return True
    if i == 113:
        return "tilt" in c
    if i in (121, 140):
        return "respond" in c
    if i in (122, 237):
        return any(a in c for a in ("mix", "taper", "respond"))
    if i == 123:
        return s in ("mtp_categorical", "rr_tilt") and "[natural" not in c
    if i == 124:
        return s == "point_vector_categorical" and "[natural" not in c
    if i == 132:
        return any(a in c for a in ("continue if", "mix", "taper"))
    if i in (146, 148):
        return "after an outcome" in c and "t=1]" not in c
    if i in (149, 150, 151):
        return any(a in c for a in ("respond", "mix", "coin", "taper", "msm_"))
    if i == 171:
        return "[baseline" in c
    if i == 181:
        return c == "d"
    # The sequential baseline reader checks every estimate together.
    return i == 197


def prop(i, f, c):
    """Adapters for declared property families, controls and inherited cells."""
    label = c.split("__")[0]
    band = f == "simultaneous_coverage"
    if i in LEARN:
        if i == 53 and re.search(r"_known_[01]$", label):
            return False
        if i == 59 and label.endswith("_natural") and "contrast" not in label:
            return False
        return i != 186 or label == "learned_rule"
    if i == 5:
        return band or ("_x" in label and "dose" not in label)
    if i == 14:
        return "dynamic" in c or band
    if i == 20:
        if f == "ipsi_primary" and label == "mean_x1":
            return False
        return (
            label.startswith(("m_", "i_"))
            or "dynamic" in c
            or f == "ipsi_primary"
            or (band and label in ("d_ltmle", "d_sdr"))
        )
    if i == 43:
        return f != "static_reduction" and "static_control" not in c
    if i == 67:
        return any(x in label for x in ("ltmle", "sdr", "hazard", "competing", "regimen_gap"))
    if i == 69:
        return label == "ltmle_jkn"
    if i == 70:
        return label.startswith(
            ("ltmle", "hazard", "competing", "sdr", "ipsi", "survival", "loss_")
        )
    if i == 82:
        return label == "tv_rule_t2"
    if i == 87:
        return label.startswith("levels")
    if i == 89:
        return label.startswith("three_arm")
    if i in (88, 90):
        return True
    if i in (86, 113, 122, 133, 134, 135, 136, 137):
        return True
    if i == 118:
        return f != "natural_course_identity"
    if i in (119, 120, 121, 138, 139, 140, 141, 142, 144, 145):
        return "dynamic" in label or band and label != "curve_always"
    if i == 123:
        return label in ("vector_node", "categorical_mtp", "survival_mtp_h2")
    if i == 132:
        return band or label in ("dynamic", "policy_mix", "msm_identity", "msm_logit")
    if i in (146, 148):
        return band or label.startswith("rule_")
    if i == 147:
        return not label.startswith("ipsi_1.0_t")
    if i in (149, 150, 151):
        return "static_contrast" not in label and not label.endswith("static")
    if i == 169:
        return label in ("rule_t3", "policy_t3")
    if i == 171:
        return True
    if i in (173, 176):
        return "known_regimes" in c and not label.endswith("never")
    if i == 181:
        return "_d_" in c and f not in ("unsolved_fits", "c1_edges")
    if i == 197:
        if label.startswith("ice_"):
            # Stacked score multipliers can include off-plan rows even on a static target.
            return not label.startswith("ice_gm_") and f != "adaptive_learners"
        return (
            (
                f == "interval_calibration"
                and label.startswith(("ht_d2_", "hajek_d2_", "ht_g_", "hajek_g_"))
            )
            or "rule" in label
            or "policy" in label
        )
    if i == 234:
        return label in {
            "categorical_ltmle",
            "categorical_ltmle_crossfit",
            "competing_crossfit",
            "deterministic_regimes",
            "incremental_grid",
            "longitudinal_msm",
            "ltmle_crossfit",
            "stochastic_regimes",
            "survival_crossfit",
            "weighted_ltmle",
            "weighted_ltmle_crossfit",
        }
    if i == 235:
        return label.startswith("categorical_ltmle") or label == "six_regimens"
    if i == 237:
        return band
    if i == 240:
        return "policy" in c and "share_" not in c
    return False


def dependency(i, s, c):
    if (
        i == 59
        and "contrast" not in c
        and "learned_rule" not in c
        and ("coin" in c or "offer" in c)
    ):
        return "known"
    if i in LEARN:
        return "learned"
    if (
        i in TILTS
        or i == 20
        and (c.startswith("i_") or s == "ipsi_primary")
        or i == 234
        and "incremental_grid" in c
    ):
        return "tilt"
    if i in WORKING or "msm" in c or s in ("msm", "law_m") or i == 20 and c.startswith("m_"):
        return "loading"
    if i == 197 and (s.endswith("ice") or c.startswith("ice_")):
        return "stacked"
    if i == 123 and (s == "rr_tilt" or c.startswith("survival_mtp")):
        return "tilt"
    return "known"


def reader(i, s, c, primary_row):
    # Several primary readers bypass the shared evidence helper. A direct
    # longitudinal read is A only under the switch specified in section 5.
    if primary_row:
        if i in (5, 43, 113, 118, 237):
            return ("A" if i == 237 else "B"), "tests/studies/point_study_helpers.py:159"
        if i in (121, 140):
            return "A", "tests/studies/categorical_longitudinal_common.py:298"
        if i in (146, 147, 148):
            return "A", "tests/studies/canonical_ltmle.py:313"
        lines = {
            20: 519,
            47: 161,
            48: 151,
            49: 176,
            50: 273,
            51: 236,
            52: 254,
            53: 343,
            54: 316,
            55: 353,
            56: 285,
            57: 349,
            58: 279,
            59: 371,
            60: 292,
            80: 197,
            82: 316,
            122: 314,
            123: 467,
            133: 261,
            134: 209,
            135: 257,
            136: 234,
            137: 232,
        }
        if i in lines:
            point_read = i in (LEARN - {60, 61, 62}) or i == 135 and s.startswith("point")
            return ("B" if point_read else "A"), f"tests/studies/{RUNNERS[i]}.py:{lines[i]}"
    if i == 58:
        return "B", "tests/studies/learned_rule_optimal_regret_properties.py:161"
    if i in (149, 150, 151):
        if s == "simultaneous_coverage":
            return "B", "tests/studies/long_horizon_properties.py:769"
        if s in ("primary",) or s.startswith(("binary_k", "categorical_k", "sdr_")):
            return "B", "tests/studies/long_horizon_primary.py:296"
        return "B", "tests/studies/long_horizon_properties.py:637"
    if s == "simultaneous_coverage":
        line = 1087 if i in (235, 237) else 659 if i == 132 else 539
        return "B", EVIDENCE + "simultaneous.py:" + str(line)
    special = {
        88: "canonical_hazard_multinode.py:487",
        89: "canonical_hazard_time_varying.py:498",
        90: "canonical_hazard_time_varying_multinode.py:421",
        67: "projection_thin_cells.py:585",
        69: "replicate_thin_projections.py:382",
        70: "working_model_few_events.py:434",
        197: "canonical_sequential_baselines.py:236",
        81: "learned_rule_ep_declared.py:472",
        220: "learned_rule_ovb_limits_properties.py:329",
        46: "learned_rule_fold_covariance_properties.py:163",
    }
    if i in special:
        return "B", "tests/studies/" + special[i]
    if i in (14, 15, 158, 161) or i in (171, 119, 138, 120, 139, 141, 142, 144, 145) and "[" in c:
        return "A", "tests/studies/canonical_ltmle.py:313"
    if i == 124:
        return "B", "tests/studies/canonical_vector_mtp.py:765"
    if i == 173:
        return "B", "tests/studies/adaptive_iptw_properties.py:214"
    if i in (43, 113) and s == "targeting_necessity" and c.endswith("__untargeted"):
        return "B", "tests/studies/" + (
            "deterministic_regime_properties.py:108"
            if i == 43
            else "stochastic_regime_properties.py:105"
        )
    if i == 113 and c.endswith("__uniform_control"):
        return "B", "tests/studies/stochastic_regime_properties.py:127"
    if i == 132 and s.startswith("sdr_"):
        return "A", "tests/studies/canonical_longitudinal_sdr.py:630"
    if i == 181:
        return (
            "A",
            "tests/studies/riesz_regimen.py:619"
            if s == "rl_n2000"
            else "tests/studies/riesz_regimen.py:351",
        )
    if i in (61, 62):
        return "A", "tests/studies/_learned_regimen_k3_law.py:876"
    if i == 87 and s == "levels":
        return "A", "tests/studies/canonical_hazard_mtp.py:519"
    if i == 86:
        if s in ("survival", "competing"):
            return "A", "tests/studies/canonical_hazard_msm.py:319"
        if s == "targeting_necessity" and "untargeted" in c:
            return "A", "tests/studies/hazard_msm_properties.py:829"
        if "difference" in s:
            return "A", "tests/studies/hazard_msm_properties.py:685"
    point = (
        i in (LEARN - {60, 61, 62}) | {5, 43, 113, 118, 124, 173, 176}
        or i == 135
        and (s.startswith("point") or c.startswith("point_"))
    )
    direct = {
        (148, "correction_necessity"): "sdr_repeated_properties.py:731",
        (146, "targeting_necessity"): "ltmle_repeated_properties.py:986",
        (141, "targeting_necessity"): "ltmle_survival_properties.py:356",
        (142, "targeting_necessity"): "ltmle_survival_crossfit_properties.py:449",
        (144, "targeting_necessity"): "ltmle_competing_properties.py:372",
    }
    if (i, s) in direct and ("uncorrected" in c or "untargeted" in c):
        return "A", "tests/studies/" + direct[i, s]
    return ("B" if point else "A"), EVIDENCE + "schema.py:54"


def groups(i, r):
    """Fit sharing follows the payload-to-cell maps, including derived controls."""
    p = r.properties()
    result = {}
    if i in (46, 58):
        entries = (p.cells_of(k[0]) for k in p.payloads(1))
    elif i == 81 or i in (67, 69, 70):
        entries = (p._cells_of(k) for k in p.payloads(1))
    elif i in LEARN - {45, 186}:
        entries = (p._cells_of(k) for k in p._payloads(r, 1))
    elif i in (5, 133, 135, 137):
        entries = (p._cells_of(k) for k in p._payloads(1))
    elif i == 134:
        entries = (p._cells_of(k) for k in p._fit_keys(1))
    elif i in (86, 88, 90):
        entries = (p.cells_of(k) for k in p._payloads(p.FIT_SETS, 1))
    elif i in (146, 147, 148):
        entries = (p._cells_of(p._payloads(((a, b, 1),))[0]) for a, b, _ in p.FIT_SETS)
    elif i in (118, 136):
        entries = (p._cells_of(k) for k in p._payloads() if k[0][2] == 0)
    elif i == 197:
        entries = (p._cells_of((name, 0)) for name in p.FIT_SETS)
    elif i == 20:
        entries = (p.cells_of((a, 0, 0)) for a in p.FIT_SETS)
    else:
        return result
    for j, cells in enumerate(entries):
        for c in cells:
            result[c] = f"key {j + 1}"
    return result


def numbers(path):
    if path.exists():
        with path.open(encoding="utf8", newline="") as fh:
            yield from csv.DictReader(fh)


def masks():
    data = {}
    repeated_counts = {}
    for tag in ("known", "events", "more", "horizon", "repair"):
        f = HERE / (tag + ".part")
        if f.exists():
            with f.open(newline="") as handle:
                for i, s, c, n, x, *rest in csv.reader(handle):
                    data[int(i), s, c] = int(n), int(x), rest[0] if rest else ""
    for engine, i in (("ltmle", 146), ("sdr", 148)):
        f = HERE / (engine + ".part")
        if f.exists():
            with f.open(newline="") as handle:
                for family, arm, *vals in csv.reader(handle):
                    repeated_counts[i, family, arm] = tuple(map(int, vals))
    return data, repeated_counts


def repeated_cells(i, r, counts, data):
    p = r.properties()
    for family, arm, _ in p.FIT_SETS:
        if (i, family, arm) not in counts:
            continue
        n, t2, t3, b2, b3, total = counts[i, family, arm]
        for name in p._cells_of(p._payloads(((family, arm, 1),))[0]):
            if name.startswith("simultaneous_coverage/"):
                hit = total
            elif "reversed_rule" in name:
                hit = b2 if "_t2" in name else b3
            else:
                hit = t2 if "_t2" in name else t3
            data[i, "property", name] = n, hit, ""
    for s, names in r.scenarios.items():
        if (i, "primary", s) in counts:
            n, t2, t3, *_ = counts[i, "primary", s]
            for name in names:
                data[i, s, name] = n, t2 if "t=2]" in name else t3, ""


def band_rows(r, cells):
    """Project only the verdict columns. A batch is at most 8192 rows."""
    import pyarrow.parquet as pq

    f = r.artifacts / "property-replicates.parquet"
    out = defaultdict(dict)
    if f.exists():
        for batch in pq.ParquetFile(f).iter_batches(
            batch_size=8192,
            use_threads=False,
            columns=["property", "cell", "replicate", "covered"],
        ):
            d = batch.to_pydict()
            for j, c in enumerate(d["cell"]):
                if c in cells and d["property"][j] == "simultaneous_coverage":
                    out[c][int(d["replicate"][j])] = bool(d["covered"][j])
    return out


def ladder(r, data, props):
    """Use the declared slope bootstrap on the committed three sizes."""
    import pandas as pd
    import pyarrow.parquet as pq

    p = r.properties()
    file = r.artifacts / "property-replicates.parquet"
    if not file.exists():
        return {}
    columns = [
        "property",
        "cell",
        "role",
        "replicate",
        "n",
        "requested_replicates",
        "failed_replicates",
        "truth",
        "estimate",
        "std_error",
        "covered",
        "rejected",
    ]
    blocks = []
    for batch in pq.ParquetFile(file).iter_batches(
        batch_size=8192, columns=columns, use_threads=False
    ):
        df = batch.to_pandas(use_threads=False)
        blocks.append(df.loc[df["property"] == "root_n_and_efficiency"].copy())
    raw = pd.concat(blocks, ignore_index=True)
    lost = np.zeros(len(raw), bool)
    for cell in raw.cell.unique():
        n, hits, ix = data[90, "property", "root_n_and_efficiency/" + cell]
        ids = list(map(int, ix.split()))
        match = (raw.cell == cell) & raw.replicate.isin(ids)
        assert match.sum() == hits and (raw.cell == cell).sum() == n
        lost |= match.to_numpy()

    def evaluate(rows):
        summary, rates = p.apply_shared_verdicts(rows, r, rate_labels=p.study.LADDER_LABELS)
        return {d["cell"]: d for d in [*summary.to_dict("records"), *rates]}

    old = evaluate(raw)
    missed = raw.copy()
    missed.loc[lost, "covered"] = 0
    omitted = raw.loc[~lost].copy()
    omitted["failed_replicates"] = omitted.requested_replicates - omitted.groupby(
        "cell"
    ).replicate.transform("size")
    miss, drop = evaluate(missed), evaluate(omitted)
    result = {}
    for c, d in old.items():
        base = props[d["property"], c]
        metric = "slope" if d["property"] == "root_n_rate" else "coverage"
        assert abs(d[metric] - float(base[metric])) < 1e-8
        before, a, b = [str(bool(v[c]["passed"])) for v in (old, miss, drop)]
        assert before == base["passed"]
        state = "closed" if a == b == before else "could turn"
        note = metric + " " + ", ".join(f"{v[c][metric]:.6f}" for v in (old, miss, drop))
        result[c] = state, a, b, note
    return result


def diagnostic(r, row, ids):
    import pyarrow.parquet as pq

    path = r.artifacts / "property-replicates.parquet"
    if not path.exists():
        return "open", "", "", "missing draws"
    hits = {}
    for batch in pq.ParquetFile(path).iter_batches(
        batch_size=8192, use_threads=False, columns=["cell", "replicate", "covered"]
    ):
        d = batch.to_pydict()
        for j, c in enumerate(d["cell"]):
            if c == row["cell"]:
                hits[int(d["replicate"][j])] = bool(d["covered"][j])
    assert len(hits) == int(row["replicates"]) and set(ids) <= hits.keys()
    remain = sum(hits.values()) - sum(hits[j] for j in ids)
    return (
        "closed",
        "True",
        "True",
        f"Report only. {remain} hits in {len(hits)} or {len(hits) - len(ids)}.",
    )


def adverse(r, row, raw, ids):
    from tests.studies.evidence.inference import clopper_pearson

    if not raw:
        return "open", "", "", "missing draws"

    def verdict(n, x):
        interval = clopper_pearson(x, n, confidence_level=r.margins.confidence_level)
        if row["role"] == "control":
            ok = interval.high < 1 - r.margins.alpha
        else:
            ok = interval.within(*r.margins.calibration_coverage)
        return str(bool(ok))

    n, x = len(raw), sum(raw.values())
    assert n == int(row["replicates"]) and abs(x / n - float(row["coverage"])) < 1e-10
    assert verdict(n, x) == row["passed"]
    lost = sum(raw.get(j, False) for j in ids)
    left = n - len(set(raw).intersection(ids))
    miss, drop = verdict(n, x - lost), verdict(left, x - lost)
    state = "closed" if miss == drop == row["passed"] else "could turn"
    return state, miss, drop, f"{x}/{n} hits. Lose {lost}. Keep {left}."


def screen_groups(i, r, entries, reps):
    # One row carries the price of a shared draw stream.
    charged = set()
    paired = {}
    counts = {}
    if i in (146, 148):
        for j, (family, arm, _) in enumerate(r.properties().FIT_SETS):
            vals = reps.get((i, family, arm))
            if vals:
                counts[f"key {j + 1}"] = vals[-1]
        for s in r.scenarios:
            vals = reps.get((i, "primary", s))
            if vals:
                counts[s] = vals[-1]
    # Charge a shared stream to a gate first, then to class B.
    for item in sorted(entries, key=lambda d: (d["gate"] == "report", d["class"] == "A")):
        group = item["stream"]
        item["fits"] = item["pair_fits"] = 0
        if item["class"] == "A" and item["flagged"] and group != "linked ladder":
            paired.setdefault(group, item)
            if group not in counts or i not in (146, 148):
                counts[group] = max(counts.get(group, 0), item["flagged"])
        if item["state"] == "wait" and group not in charged and group != "linked ladder":
            item["fits"] = min(400, int(item["draws"] or 400))
            charged.add(group)
    for group, item in paired.items():
        item["pair_fits"] = 2 * counts[group]
    return entries


def inventory(i, r, data, reps):
    entries = []
    if i not in RUNNERS:
        return entries
    assert r.runner_module.split(".")[-1] == RUNNERS[i]
    if i in (146, 148):
        repeated_cells(i, r, reps, data)
    streams = groups(i, r)
    primary_rows = any(r.artifacts.glob("replicates.*"))
    property_rows = any(r.artifacts.glob("property-replicates*"))
    if i == 197:
        for (j, slot, key), value in list(data.items()):
            if (
                j == 197
                and "rule" in key
                and slot == "property"
                and key.startswith("interval_calibration/")
            ):
                # A shared status check precedes each set of rows.
                assert value[1] == 0 and not any(
                    v[1] for (idx, _, _), v in data.items() if idx == 197
                )
                for cell in r.property_cells["interval_calibration"]:
                    if cell.startswith(key.split("/")[1].split("rule")[0]):
                        data[i, slot, "interval_calibration/" + cell] = value
    if i == 240:
        p = r.properties()
        # Every setting uses sample_seed(replicate), including reported fits.
        cells = [c for k in p.payloads(1) for c in p._cells_of(k) if "policy" in c]
        values = {data[i, "property", c] for c in cells if (i, "property", c) in data}
        if values:
            assert len(values) == 1
            for c in cells:
                data[i, "property", c] = next(iter(values))
    if i == 181:
        for (j, slot, key), value in list(data.items()):
            if j == 181 and slot == "property" and "_d_" in key:
                cell = key.split("/")[1]
                if key.startswith("interval_calibration/"):
                    data[i, slot, "oracle_condition/" + cell] = value
                if cell.startswith("A-both_d_") and "__" not in cell:
                    data[i, slot, "direct_analytic_se/rl__D-both_over_" + cell] = value
    perf = {
        (d["scenario"], d["estimand"]): d
        for d in numbers(r.artifacts / "performance-tests.csv")
        if d["implementation"] == r.implementation
    }
    paired = {(d["scenario"], d["estimand"]): d for d in numbers(r.artifacts / "equivalence.csv")}
    props = {(d["property"], d["cell"]): d for d in numbers(r.artifacts / "properties.csv")}
    rates = (
        ladder(r, data, props)
        if i == 90
        and all(
            (i, "property", f + "/" + c) in data for f, c in props if f == "root_n_and_efficiency"
        )
        else {}
    )
    active = {
        c
        for (j, s, c), (n, x, _) in data.items()
        if j == i and x and c.startswith("simultaneous_coverage/")
    }
    raw = band_rows(r, {c.split("/", 1)[1] for c in active}) if active else {}

    def add(kind, s, c, d):
        key = c if kind != "property" else s + "/" + c
        slot = s if kind != "property" else "property"
        stream = s if kind != "property" else streams.get(key, key)
        if kind == "property" and key not in streams:
            stream = key.split("__")[0]
            if s == "root_n_and_efficiency":
                stream = key
            if i == 132 and c.startswith("msm_"):
                stream = "calibration msm"
            if i == 181:
                stream = ("wrong " if c.startswith("C-") else "ladder ") + re.search(
                    r"_n(\d+)", c
                )[1]
            if i == 186:
                stream = "learned_rule"
            if i == 20 and s == "repeat_stability":
                stream = "stability " + c[0]
        if s == "root_n_rate":
            stream = "linked ladder"
            base = c.rsplit("__", 1)[0] if "__" in c else ""
            parts = [
                v
                for (j, ph, k), v in data.items()
                if i == j and ph == "property" and k.startswith("root_n_and_efficiency/" + base)
            ]
            if parts:
                data[i, slot, key] = sum(v[0] for v in parts), sum(v[1] for v in parts), ""
        category, source = reader(i, s, c, kind != "property")
        rule = dependency(i, s, c)
        n = r.replicates if kind != "property" else int(float(d.get("replicates") or 0))
        if kind == "property" and d.get("failed_replicates"):
            n += int(float(d["failed_replicates"]))
        baseline = d.get("passed", d.get("comparison_conclusion", ""))
        state, miss, drop, note = "open", "", "", ""
        x = ""
        if not d:
            note = "missing summary"
        elif not (property_rows if kind == "property" else primary_rows):
            note = "missing draws"
        elif rule != "known":
            state = "wait"
        elif (i, slot, key) in data:
            n, x, index = data[i, slot, key]
            if s == "simultaneous_coverage" and x and index:
                assert n == int(float(d["replicates"])) + int(
                    float(d.get("failed_replicates") or 0)
                )
            if not x or category == "A":
                state = "closed"
                miss = drop = baseline
            elif i == 90 and c in rates:
                state, miss, drop, note = rates[c]
            elif i == 151 and d["role"] == "diagnostic" and index:
                # long_horizon_properties.py:945 always accepts diagnostic rows.
                state, miss, drop, note = diagnostic(r, d, list(map(int, index.split())))
            elif s == "simultaneous_coverage" and index:
                state, miss, drop, note = adverse(r, d, raw[c], list(map(int, index.split())))
            else:
                note = "check flagged rows"
        else:
            note = "mask pending"
        if kind in ("paired", "parity") and d:
            prefix_n = r.reference_replicates.get(s, r.replicates)
            if prefix_n < n:
                # Every known shortened reference series here has an empty mask.
                assert x in (0, "")
                n = prefix_n
        if kind == "paired" and r.paired_role == "descriptive":
            kind = "report"
            note = "Descriptive pair."
        if kind == "parity":
            note = d.get("gate", "") + " " + d.get("quantity", "")
            if d.get("graded") == "False":
                kind = "report"
        if kind == "property" and d.get("role") == "diagnostic":
            kind = "report"
        if kind == "performance" and s in r.reported_scenarios:
            kind = "report"
        role = d.get("role", "")
        if kind == "parity":
            role = note
        elif note == "Descriptive pair.":
            role = "descriptive"
        entries.append(
            dict(
                study=r.slug,
                gate=kind,
                family=s,
                cell=c,
                role=role,
                **{"class": category},
                reader=source,
                rule=rule,
                draws=n or "",
                flagged=x,
                before=baseline,
                miss=miss,
                omit=drop,
                state=state,
                stream=stream,
                note=note,
            )
        )

    for s, names in r.scenarios.items():
        for c in names:
            if primary(i, s, c):
                add("performance", s, c, perf.get((s, c), {}))
                if r.reference and (s, c) in r.paired_cells():
                    add("paired", s, c, paired.get((s, c), {}))
    declaration = getattr(r.runner(), "PARITY", None)
    if declaration is not None and hasattr(declaration, "cells"):
        observed = {
            (v["gate"], v["scenario"], v["estimand"], v["quantity"]): v
            for v in numbers(r.artifacts / "parity.csv")
        }
        for cell in declaration.cells:
            s, c = cell.scenario, cell.estimand
            if primary(i, s, c):
                for q in ("gcomp",) if cell.gate == "G-C" else ("estimate", "std_error"):
                    add("parity", s, c, observed.get((cell.gate, s, c, q), {}))
    declared = dict.fromkeys((f, c) for f, names in r.property_cells.items() for c in names)
    for f, c in dict.fromkeys([*declared, *props]):
        if prop(i, f, c):
            add("property", f, c, props.get((f, c), {}))
    return screen_groups(i, r, entries, reps)


def table(studies, rebuild=False):
    data, reps = masks()
    rows = []
    fields = [
        "study",
        "gate",
        "family",
        "cell",
        "role",
        "class",
        "reader",
        "rule",
        "draws",
        "flagged",
        "before",
        "miss",
        "omit",
        "state",
        "stream",
        "fits",
        "pair_fits",
        "note",
    ]
    with OUT.open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        for i, r in enumerate(studies):
            if r.slug in FLOORS:
                continue
            if rebuild and i in RUNNERS:
                assert r.runner_module.split(".")[-1] == RUNNERS[i]
                generate(i, r)
                data, reps = masks()
            items = inventory(i, r, data, reps)
            if not items:
                items = [
                    {
                        "study": r.slug,
                        "gate": "scope",
                        "state": "outside",
                        "reader": r.runner_module.replace(".", "/") + ".py",
                        "note": (
                            outside(i) + f" {len(r.scenarios)} scenarios. "
                            f"{len(r.property_cells)} property families."
                        ),
                    }
                ]
            rows.extend(items)
            w.writerows(items)
            f.flush()
            if rebuild:
                print(i, r.slug, len(items), flush=True)
    return rows


def outside(i):
    if i == 174:
        return "Known rules in five scenarios. No flag in 1000 draws of each. Plug-in standard errors enter the agreement."
    if i == 98:
        return "Continuous time. No discrete event visit."
    if i == 143:
        return "Only always and never enter these rows."
    if i == 175:
        return "Missing outcome and estimated mechanism. No interval."
    if i == 83:
        return "Separable arms checked separately."
    if i in {76, 109, 111, 112, 114, 115, 116, 117, 125, 126, 127, 128, 129, 130, 131}:
        return "Continuous dose. No categorical visit."
    if i in {
        35,
        36,
        37,
        71,
        72,
        73,
        74,
        75,
        77,
        78,
        79,
        91,
        92,
        93,
        94,
        95,
        96,
        97,
        98,
        99,
        100,
        101,
        177,
        178,
        198,
        199,
        200,
        201,
        202,
        203,
        204,
        205,
        221,
        222,
        223,
        224,
        225,
        226,
        227,
        228,
        229,
        230,
        231,
        232,
        233,
        239,
        247,
    }:
        return "No interval for an in-scope mean enters the verdict."
    return "No varying treatment within scored levels of the declared targets."


from functools import lru_cache


@lru_cache(maxsize=8)
def transitions(K, m, law):
    """Index probabilities by full history. There are at most 15552 histories."""
    from tests import discrete_law_longitudinal_horizon as d

    probs = []
    w = np.arange(4, dtype=float)
    prev = np.zeros(4, int)
    past = np.zeros(4)
    for t in range(1, K + 1):
        cov = None
        if t > 1:
            cov = d.covariate_probability(t, m, w, prev, past)
            w = w.repeat(2)
            prev = prev.repeat(2)
            past = np.arange(len(w)) % 2
        tr = np.cumsum(d.treatment_probabilities(t, m, law, w, past, prev), axis=1)
        w = w.repeat(m)
        past = past.repeat(m)
        prev = np.arange(len(w)) % m
        retain = d.retention_probability(t, m, law, w, past, prev)
        probs.append((cov, tr[:, 0], tr[:, 1], retain))
    h = np.arange(len(w))
    arms, covs = [], []
    for t in range(K, 0, -1):
        arms.insert(0, h % m)
        h //= m
        covs.insert(0, h % 2 if t > 1 else np.zeros(len(w)))
        if t > 1:
            h //= 2
    assert np.array_equal(w, h)
    py = d.outcome_probability(K, m, w, arms, covs, null=law.null_outcome)
    return probs, py


def prefix(K, m, law, n, seed, size):
    probs, py = transitions(K, m, law)
    rng = np.random.default_rng(seed)
    assert n % 2 == size % 2 == 0
    w = rng.integers(0, 4, size)
    rng.bit_generator.advance((n - size) // 2)

    def u():
        x = rng.random(size)
        if n > size:
            rng.bit_generator.advance(n - size)
        return x

    h = w
    live = np.ones(size, bool)
    arms, covs = [], [None]
    for cov, t0, t1, retain in probs:
        if cov is not None:
            l = u() < cov[h]
            covs.append(l)
            h = h * 2 + l
        q = u()
        a = (q > t0[h]).astype(np.int64)
        if m == 3:
            a += q > t1[h]
        h = m * h + a
        arms.append(a)
        live &= u() < retain[h]
    return w, arms, covs, live, u() < py[h]


def check_prefix():
    from tests import discrete_law_longitudinal_horizon as d

    for m in (2, 3):
        for K in (3, 4, 5):
            f = d.draw(K, m, 4000, 910)
            w, a, _l, k, y = prefix(K, m, d.L_R, 4000, 910, 512)
            assert np.array_equal(f.W[:512], w)
            assert np.array_equal(f.Y[:512], np.where(k, y, np.nan), equal_nan=True)
            for t in range(K):
                z = f[f"A{t + 1}"].to_numpy()[:512]
                assert np.all((z == a[t]) | np.isnan(z))


@lru_cache(maxsize=1)
def support():
    from tests.studies.ltmle_repeated_law import CONTINUOUS

    df = CONTINUOUS.paths
    cdf = df.p.to_numpy().cumsum()
    return cdf / cdf[-1], {c: df[c].to_numpy() for c in df if re.fullmatch("[ACY][123]", c)}


def sample_repeated(n, seed, continuous, size):
    """Draw only scored followers. Sample each registered random stream in order."""
    if continuous:
        cdf, cols = support()
        idx = cdf.searchsorted(np.random.default_rng(seed).random(size), side="right")
        return {c: v[idx] for c, v in cols.items()}
    from cleverly.datasets import longitudinal as d

    g = np.random.default_rng(seed)
    w = g.integers(0, 3, size=n)[:size].astype(float)
    out = {}

    def bern(prob):
        # NumPy inverts the smaller tail for Binomial(1,p).
        u = g.random(size)
        if n > size:
            g.bit_generator.advance(n - size)
        return np.where(prob <= 0.5, u > 1 - prob, u <= prob).astype(float)

    l1 = prev = y = y2 = np.zeros(size)
    for t in (1, 2, 3):
        if t == 1:
            l = l1
            pa = d._repeated_logit(d._REPEATED_A1, w=w)
        else:
            l = bern(d._repeated_logit(d._REPEATED_L, w=w, a=prev, y=y, l1=l1))
            pa = d._repeated_logit(d._REPEATED_A, w=w, l=l, y=y, a=prev, y2=y2)
        a = bern(pa)
        pc = (
            d._repeated_logit(d._REPEATED_C1, w=w, a=a)
            if t == 1
            else d._repeated_logit(d._REPEATED_C, l=l, y=y, a=a, y2=y2)
        )
        out[f"A{t}"] = a
        out[f"C{t}"] = bern(pc)
        y2, y = y, bern(d._repeated_outcome(w, a, l, y, y2, l1))
        out[f"Y{t}"] = y
        prev, l1 = a, l
    return out


def repeat_fast(engine):
    from tests.studies.evidence.seeds import replicate_seed, stream_seed

    p = import_module("tests.studies." + engine + "_repeated_properties")
    r = p.STUDY
    m = r.runner()
    finished = masks()[1]
    i = 148 if engine == "sdr" else 146
    for family, arm, b in sorted(p.FIT_SETS, key=lambda t: t[2]) + [
        ("primary", s, r.replicates) for s in r.scenarios
    ]:
        if (i, family, arm) in finished:
            continue
        n = (
            r.n_of(arm)
            if family == "primary"
            else (p.fit_n(family, arm) if i == 148 else p.family_n(family))
        )
        continuous = arm.startswith("continuous")
        counts = [0] * 5
        for j in range(b):
            seed = (
                replicate_seed(r, arm, j)
                if family == "primary"
                else stream_seed(r, "property_sample", family, arm, j)
            )
            size = (
                n if j < 2 or family == "rule_necessity" else min(n, 1024 if continuous else 4096)
            )
            x = sample_repeated(n, seed, continuous, size)
            if size < n:
                # Only skip the tail when both values are already witnessed in
                # every possible arm at every scored visit of each horizon.
                full = False
                live = (x["A1"] == 1) & (x["C1"] == 1)
                for t in (2, 3):
                    live &= (x[f"A{t}"] == (x[f"Y{t - 1}"] > 0)) & (x[f"C{t}"] == 1)
                    for v in range(2, t + 1):
                        for b0 in (0, 1):
                            z = x[f"Y{t}"][live & (x[f"A{v}"] == b0)]
                            if not len(z) or np.ptp(z) <= 1e-12:
                                full = True
                if not full:
                    continue
                x = sample_repeated(n, seed, continuous, n)
            if j in (0, 1):
                f = (
                    m.draw_scenario(arm, n, j)[0]
                    if family == "primary"
                    else p.sample(arm, seed, n)
                )
                for c, v in x.items():
                    seen = f[c].notna().to_numpy()
                    assert np.array_equal(v[seen], f[c].to_numpy()[seen]), (arm, c)
            h = False
            for rev in range(1 + int(family == "rule_necessity")):
                keep = (x["A1"] == 1) & (x["C1"] == 1)
                for t in (2, 3):
                    a = x[f"A{t}"]
                    keep &= (a == ((x[f"Y{t - 1}"] > 0) ^ bool(rev))) & (x[f"C{t}"] == 1)
                    hit = constant(x[f"Y{t}"], keep, [x[f"A{v}"] for v in range(2, t + 1)])
                    counts[rev * 2 + t - 2] += int(hit)
                    h |= hit
            counts[4] += int(h)
        save(engine, (family, arm, b), counts)


def default_check(r):
    """Recreate only the nonempty masks. Keep the replicate IDs for deletion."""
    p = r.properties()
    ids = defaultdict(list)
    sizes = defaultdict(int)
    for k in p._payloads():
        label, j, _, _n, _ = k[0]
        if label not in ("survival_crossfit", "competing_crossfit"):
            continue
        f = p._draw(k)[0]
        # Independent grouping at the second visit. Compare to the generic mask.
        keep = (f.A1 == 1) & (f.C2 == 1) & (f.A2 == (f.L2 > 0))
        test = []
        for col in ("Y2",) if label == "survival_crossfit" else ("R2", "D2"):
            y = f[col].to_numpy()
            vals = [y[keep.to_numpy() & (f.A2.to_numpy() == a)] for a in (0, 1)]
            test.append(any(len(v) > 0 and v.min() == v.max() for v in vals))
        assert test == frame_mask(f, "long")
        for c in p._cells_of(k):
            sizes[c] += 1
            result = ids[c]
            if any(test):
                result.append(j)
    for c, ix in ids.items():
        save("repair", (234, "property", c), [sizes[c], len(ix), " ".join(map(str, ix))])


def stability(p):
    hit = any(frame_mask(p.stability_sample("d"), "end"))
    for c in p.cells_of(("d", 0, 0)):
        save("repair", (20, "property", c), [p.STABILITY_TRIALS, int(hit) * p.STABILITY_TRIALS])


def sdr_calibration(p):
    for name, kind in [("discrete", "end"), ("policy", "cat_mix")]:
        hits = []
        for k in p._payloads(None):
            if k[0] == "fit_set" and k[1][0] == "interval_calibration" and k[1][-1] == name:
                cells = p._cells_of(k)
                hits.append(any(frame_mask(p._draw(k), kind)))
        assert len(hits) == 4000
        for c in cells:
            save("repair", (132, "property", c), [len(hits), sum(hits)])


def policy_support(p):
    from tests import discrete_law_longitudinal_policy as policy
    from tests.discrete_law_longitudinal_multivalue import ARM_LABELS

    t1, t2 = (np.rint(np.cumsum(t, axis=-1) * 4) for t in (policy.POLICY1, policy.POLICY2))
    counts = defaultdict(int)
    totals = defaultdict(int)
    for k in p._payloads(None):
        if k[0] != "fit_set":
            continue
        family, label, _, j, n, _, law = k[1]
        if law == "survival_policy":
            f = p._draw(k)
            y = f.Y2.to_numpy()
            keep = (f.Y1.to_numpy() == 0) & np.isfinite(y)
            hit = constant(y, keep, [f.A1.to_numpy(), f.A2.to_numpy()])
            cells = p._cells_of(k)
        elif family == "randomizer_projection":
            f = p._draw(k)
            g = np.random.default_rng([p._seed(family, label, j), 1])
            e1, e2 = (g.integers(0, 4, n) for _ in range(2))
            a, b = f.A1.to_numpy(), f.A2.to_numpy()
            w, l = f.W.to_numpy(int), f.L2.to_numpy(int)
            v1 = (e1[:, None] >= t1[w]).sum(axis=1)
            v2 = (e2[:, None] >= t2[w, v1, l]).sum(axis=1)
            labels = np.asarray(ARM_LABELS, dtype=object)
            hit = constant(f.Y.to_numpy(), (a == labels[v1]) & (b == labels[v2]), [a, b])
            cells = [p._cells_of(k)[1]]
        else:
            continue
        for c in cells:
            totals[c] += 1
            counts[c] += int(hit)
    for c, n in totals.items():
        save("repair", (122, "property", c), [n, counts[c]])


def comparators(r):
    m, p = r.runner(), r.properties()
    totals = defaultdict(int)
    counts = defaultdict(int)

    def read(slot, names, f):
        a, y, w = (f[c].to_numpy() for c in ("A", "Y", "W1"))
        coin = constant(y, np.isfinite(y), [a])
        offer = constant(y, (a == 0) | (w > 0), [a])
        for c in names:
            if dependency(59, slot, c) == "known":
                counts[slot, c] += int(coin if "coin" in c else offer)
                totals[slot, c] += 1

    for s, names in r.scenarios.items():
        for j in range(r.replicates):
            read(s, names, m.draw_scenario(s, r.n_of(s), j)[0])
    for k in p._payloads(r, None):
        read("property", p._cells_of(k), p._draw(k))
    for (slot, c), n in totals.items():
        save("repair", (59, slot, c), [n, counts[slot, c]])


def generate(i, r):
    """Rebuild from the frozen declaration. No study runner or fit is executed."""
    if i in {
        43,
        113,
        173,
        176,
        234,
        235,
        237,
        119,
        138,
        141,
        142,
        144,
        145,
        121,
        140,
        122,
        132,
        14,
        15,
        158,
        161,
        120,
        139,
    }:
        known(i, r)
    if i in {169, 14, 132, 120, 139, 181, 20}:
        extras(i, r)
    if i in {87, 88, 89, 90}:
        hazard(i, r)
    if i in {82, 123, 124, 171, 197, 240}:
        more(i, r)
    if i == 59:
        comparators(r)
    if i == 20:
        stability(r.properties())
    if i == 122:
        policy_support(r.properties())
    if i == 132:
        sdr_calibration(r.properties())
    if i == 234:
        default_check(r)
    if i in (146, 148):
        repeat_fast("ltmle" if i == 146 else "sdr")
    if i in (149, 150, 151):
        if i == 149:
            check_prefix()
        horizon(i, r)


def audit(rows):
    from collections import Counter

    assert len({d["study"] for d in rows}) == 245
    gates = [d for d in rows if d["gate"] not in ("scope", "report")]
    assert all(":" in d["reader"] for d in gates)
    assert all(
        0 <= int(d["flagged"]) <= int(d["draws"])
        for d in gates
        if d["rule"] == "known" and d["state"] != "open"
    )
    det = [d for d in gates if d["study"] == "deterministic-regimes"]
    assert Counter(d["gate"] for d in det) == {"performance": 2, "paired": 2, "property": 17}
    assert all(d["flagged"] == 0 for d in det if d["state"] != "open")
    check = [
        d
        for d in gates
        if d["study"] == "longitudinal-repeated-sdr"
        and d["family"] == "correction_necessity"
        and d["cell"] == "rule_t3__uncorrected"
    ]
    assert len(check) == 1 and check[0]["reader"].endswith("sdr_repeated_properties.py:731")
    if check[0]["state"] != "open":
        assert (check[0]["draws"], check[0]["flagged"]) == (1000, 21)
        assert (
            sum(
                d["pair_fits"]
                for d in rows
                if d["study"] == check[0]["study"] and d["stream"] == check[0]["stream"]
            )
            == 62
        )
    print("Gates", Counter((d["class"], d["state"]) for d in gates))
    print("Reports", Counter(d["state"] for d in rows if d["gate"] == "report"))
    for field in ("fits", "pair_fits"):
        n = sum(d.get(field, 0) for d in rows)
        print(field, n, "hours", round(0.1 * n / 3600, 3), round(1.1 * n / 3600, 3))
    for d in rows:
        if d["state"] in ("open", "could turn"):
            print(d["study"], d["family"], d["cell"], d["state"], d["note"])


if __name__ == "__main__":
    action = sys.argv[1:] or ["all"]
    if action not in (["all"], ["table"]):
        raise SystemExit("Use all to generate masks or table to read saved masks.")
    audit(table(records(), rebuild=action == ["all"]))
