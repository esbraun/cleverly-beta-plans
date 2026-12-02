"""Stage 0 decision and pilot gates for the X130 A3 pilot (plan-A3.md rev A3-6, section 6).

Mechanical: reads the JSONL checkpoints and applies the declared rules in ``design.py``.
"""

from __future__ import annotations

import glob
import json
import os

import numpy as np
from scipy import stats

import design as D


def load(folder):
    out = {}
    for f in sorted(glob.glob(os.path.join(folder, "*.jsonl"))):
        for line in open(f):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            out.setdefault(rec["arm"], {})[rec["index"]] = rec
    return out


def cp(k, n):
    lo = 0.0 if k == 0 else float(stats.beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(0.975, k + 1, n - k))
    return lo, hi


def tint(x):
    x = np.asarray(x, float)
    if len(x) < 2:
        return float(x.mean()) if len(x) else float("nan"), float("nan"), float("nan")
    m = float(x.mean()); h = float(stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)))
    return m, m - h, m + h


def ok(recs):
    return [r for _, r in sorted(recs.items()) if r.get("status") == "ok"]


# ------------------------------------------------------------------------------ stage 0


def entry_readings(recs, law):
    import core  # first: it puts the declared cleverly-tmle checkout on sys.path
    from cleverly.validation._readings import EquivalenceBands, band_readings

    psi = [x for _, r in sorted(recs.items()) for x in r["psi"]]
    se = [x for _, r in sorted(recs.items()) for x in r["se"]]
    if len(psi) < 3:
        return None
    b, ratio, cov = band_readings(np.asarray(psi), np.asarray(se), core.truth(law), EquivalenceBands())
    return dict(draws=len(psi), bias=[b.estimate, b.lower, b.upper], se_ratio=[ratio.estimate, ratio.lower, ratio.upper],
                coverage=[cov.estimate, cov.lower, cov.upper], bias_inside=b.inside, coverage_inside=cov.inside,
                se_ratio_inside=ratio.inside, entered=bool(b.inside and cov.inside))


def _entries(data, entries, expected_draws):
    out = {}
    for e in entries:
        recs = data.get(e["name"], {})
        law = D.CELLS[e["cell"]][0]
        rd = entry_readings(recs, law)
        draws = sum(len(r["psi"]) + len(r["errors"]) for r in recs.values())
        out[e["name"]] = dict(complete=draws >= expected_draws, attempted=draws, readings=rd)
    return out


def _samples(data, arms, expected_samples):
    out = {}
    for a in arms:
        recs = data.get(a["name"], {})
        good = ok(recs)
        fails = [r["index"] for r in good if r["readings"]["fail"]["bias"] or r["readings"]["fail"]["coverage"]]
        out[a["name"]] = dict(complete=len(recs) >= expected_samples, samples=len(recs), ok=len(good),
                              refused=[r["index"] for r in recs.values() if r.get("status") != "ok"],
                              confident_fails=len(fails), failing_indices=fails,
                              rows=[_row(r) for r in good])
    return out


def stage0b(folder, s0res, expected_draws, expected_samples):
    """Stage 0b's stop rule for the binary type (rev A3-5, A3-6).

    Each B2 witness has its own rule: it stops if it fails entry or has at least STAGE0_STOP_FAILS
    confident fails in its 10 samples. Cell B runs if stage 0's kept P-qg entries entered and at
    least one witness is GO; only the GO witnesses' B2 arms run, and B2 holds only if each of them
    holds. A stopped witness is not replaced.
    """
    data = load(folder)
    entries = _entries(data, D.ENTRY0B, expected_draws)
    for name in D.STAGE0_ENTRIES_KEPT["B"]:
        entries[name] = dict(s0res["entries"][name], source=" (stage 0, kept)")
    s0 = _samples(data, D.STAGE0B, expected_samples)
    complete = all(e["complete"] for e in entries.values()) and all(x["complete"] for x in s0.values())
    kept_fail, witnesses = [], {}
    for name in D.STAGE0_ENTRIES_KEPT["B"]:
        rd = entries[name]["readings"]
        if rd is None or not rd["entered"]:
            kept_fail.append(f"{name} fails entry (bias or coverage interval not inside its band)")
    for w, arms in D.WITNESS_ARMS.items():
        why = []
        rd = entries[arms["entry"]]["readings"]
        if rd is None or not rd["entered"]:
            why.append(f"{arms['entry']} fails entry (bias or coverage interval not inside its band)")
        k = s0[arms["stage0b"]]["confident_fails"]
        if k >= D.STAGE0_STOP_FAILS:
            why.append(f"{arms['stage0b']} has {k} confident fails (stop at {D.STAGE0_STOP_FAILS})")
        witnesses[w] = dict(decision="STOP" if why else "GO", reasons=why)
    go = [w for w, x in witnesses.items() if x["decision"] == "GO"]
    reasons = kept_fail + [f"witness {w} stops: {r}" for w, x in witnesses.items() for r in x["reasons"]]
    reasons.append(f"B2 witnesses GO: {go}" if go else "no B2 witness is GO")
    b = "INCOMPLETE" if not complete else ("STOP" if kept_fail or not go else "GO")
    decision = {"B": b, "B_reasons": reasons, "B_witnesses": {w: x["decision"] for w, x in witnesses.items()},
                "C": s0res["decision"]["C"], "C_reasons": ["from stage 0; not rerun"]}
    return dict(entries=entries, stage0=s0, witnesses=witnesses, decision=decision)


def stage0(folder, expected_draws, expected_samples):
    data = load(folder)
    entries = _entries(data, D.ENTRY, expected_draws)
    s0 = _samples(data, D.STAGE0, expected_samples)
    decision = {}
    need = {"C": ["entry-C-P-ok2", "entry-C-P-qg"], "B": ["entry-B-P-ok2", "entry-B-P-qg", "entry-L2s-P-qg"]}
    for cell, names in need.items():
        reasons = []
        complete = all(entries[x]["complete"] for x in names) and s0[f"s0-{cell}-P-ok2"]["complete"]
        for x in names:
            rd = entries[x]["readings"]
            if rd is None or not rd["entered"]:
                reasons.append(f"{x} fails entry (bias or coverage interval not inside its band)")
        k = s0[f"s0-{cell}-P-ok2"]["confident_fails"]
        if k >= D.STAGE0_STOP_FAILS:
            reasons.append(f"s0-{cell}-P-ok2 has {k} confident fails (stop at {D.STAGE0_STOP_FAILS})")
        decision[cell] = "INCOMPLETE" if not complete else ("STOP" if reasons else "GO")
        decision[cell + "_reasons"] = reasons
    return dict(entries=entries, stage0=s0, decision=decision)


def _row(r):
    rd = r["readings"]
    return dict(index=r["index"], seed=r["sample_seed"], chosen=r["selection"]["chosen"],
                yours_tied=r["selection"]["yours_tied"], U_over_s2=round(rd["U_over_s2"], 4),
                bias=[round(x, 3) for x in rd["bias"]], se_ratio=[round(x, 3) for x in rd["se_ratio"]],
                coverage=[round(x, 3) for x in rd["coverage"]], coverage_plain=[round(x, 3) for x in rd["coverage_plain"]],
                places=rd["places"], failed_refits=r["failed_refits"])


# ---------------------------------------------------------------------------------- pilot


def _fails(recs, which=("bias", "coverage")):
    return sum(1 for r in recs if any(r["readings"]["fail"][w] for w in which))


def _sl_weights(recs):
    """Mean recorded Super Learner weights over a witness's samples (refits), if recorded."""
    ws = [r["sl_weights_refits"] for r in recs if r.get("sl_weights_refits")]
    if not ws:
        return None
    return {k: round(float(np.mean([w[k] for w in ws])), 3) for k in ws[0]}


def pilot(folder, decision, entries=None):
    """The gates, controls and printed rows. ``entries``: every entry's readings by name (stage 0
    and stage 0b), for S6's entry rule; ``decision`` may carry ``B_witnesses`` from stage 0b."""
    entries = entries or {}
    data = load(folder)
    get = lambda name: ok(data.get(name, {}))  # noqa: E731
    out = dict(decision=decision, gates={}, controls={}, printed={})
    out["records"] = {name: dict(total=len(recs), ok=sum(1 for r in recs.values() if r.get("status") == "ok"),
                                 not_ok={str(i): r.get("status") for i, r in recs.items() if r.get("status") != "ok"},
                                 failed_refits=sum(r.get("failed_refits", 0) for r in recs.values()))
                      for name, recs in sorted(data.items())}
    g = out["gates"]

    def detect(name, cell, dmin, tmin):
        recs = get(name)
        k = sum(1 for r in recs if r["readings"]["fail"]["right_signed"])
        m, lo, hi = tint([r["readings"]["bias"][0] for r in recs])
        return dict(samples=len(recs), right_signed_fails=k, cp=cp(k, len(recs)) if recs else None,
                    detect_pass=k >= dmin, mean_bias=m, t_interval=[lo, hi], keep_pass=bool(lo >= tmin),
                    mean_fraction=m / D.PMIS_TRUTH[cell])

    def fa(name, cap):
        recs = get(name)
        k = _fails(recs)
        ks = sum(1 for r in recs if r["readings"]["fail"]["se_ratio"])
        return dict(samples=len(recs), fails=k, cp=cp(k, len(recs)) if recs else None, pass_=k <= cap,
                    se_ratio_fails=ks, se_ratio_within_cap=ks <= cap,
                    blind_note=sum(1 for r in recs if r["selection"]["yours_tied"]))

    if decision.get("C") == "GO":
        d = detect("C-P-mis", "C", D.G_DETECT_MIN, D.G4_MIN)
        g["G1"] = dict(d, passed=d["detect_pass"]); g["G4"] = dict(d, passed=d["keep_pass"])
        x = fa("C-P-ok2", D.G_OK2_MAX); g["G2"] = dict(x, passed=x["pass_"])
        x = fa("C-P-qg", D.G_QG_MAX); g["G3"] = dict(x, passed=x["pass_"])
        ins = get("C-P-ins")
        k = sum(1 for r in ins if r["readings"]["fail"]["se_short"])
        g["S6_Pins"] = dict(samples=len(ins), below=k, passed=k >= D.S6_MIN,
                            ratio_U=[r["readings"]["se_ratio"] for r in ins],
                            ratio_plain=[r["readings"]["se_ratio_plain"] for r in ins])
        c1 = detect("C-P-mis-main", "C", D.G_DETECT_MIN, D.G4_MIN)
        out["controls"]["c1_C"] = dict(c1, shows_effect=bool(not c1["detect_pass"] and not c1["keep_pass"]))
        qg = get("C-P-qg")
        k = _fails(qg, ("bias_plain", "coverage_plain"))
        out["controls"]["c2_C"] = dict(samples=len(qg), plain_fails=k, shows_effect=k > D.G_QG_MAX)
    if decision.get("B") == "GO":
        d = detect("B-P-mis", "B", D.G_DETECT_MIN, D.B4_MIN)
        g["B1"] = dict(d, passed=d["detect_pass"]); g["B4"] = dict(d, passed=d["keep_pass"])
        # B2 (rev A3-6): each GO witness under the same cap; B2 holds only if each holds
        ran = [w for w in D.WITNESSES["B"] if decision.get("B_witnesses", {}).get(w, "GO") == "GO"]
        parts = {}
        for w in ran:
            arm_ = D.WITNESS_ARMS[w]["pilot"]
            x = fa(arm_, D.G_OK2_MAX)
            parts[w] = dict(x, passed=x["pass_"], sl_weights=_sl_weights(get(arm_)))
            g[f"B2_{w}"] = parts[w]
        g["B2"] = dict(witnesses=ran, stopped=[w for w in D.WITNESSES["B"] if w not in ran],
                       passed=bool(ran) and all(v["passed"] for v in parts.values()),
                       claim=("flexible-outcome and class-holding witnesses" if ran == D.WITNESSES["B"] else
                              f"narrowed: only {ran} ran; the stopped witness's case is untested"))
        x = fa("B-P-qg", D.G_QG_MAX); g["B3"] = dict(x, passed=x["pass_"])
        x = fa("L2s-P-qg", D.B5_MAX); g["B5"] = dict(x, passed=x["pass_"])
        c1 = detect("B-P-mis-main", "B", D.G_DETECT_MIN, D.B4_MIN)
        out["controls"]["c1_B"] = dict(c1, shows_effect=bool(not c1["detect_pass"] and not c1["keep_pass"]))
        qg = get("B-P-qg")
        out["printed"]["c2_B_plain_fails"] = _fails(qg, ("bias_plain", "coverage_plain"))
    # S6 (rev A3-6, review 3 M2): a witness's SE-ratio count enters S6 only if its entry SE-ratio
    # interval lies inside SE_BAND; otherwise the count is printed and S6 names what it rests on.
    caps = {"C-P-ok2": D.G_OK2_MAX, "C-P-qg": D.G_QG_MAX, "B-P-ok3": D.G_OK2_MAX, "B-P-ok4": D.G_OK2_MAX,
            "B-P-qg": D.G_QG_MAX}
    counted, printed_only = {}, {}
    for arm_, ent in D.S6_COUNTS.items():
        recs = get(arm_)
        if not recs:
            continue
        ks = sum(1 for r in recs if r["readings"]["fail"]["se_ratio"])
        rd = (entries.get(ent) or {}).get("readings")
        inside = bool(rd and D.SE_BAND[0] < rd["se_ratio"][1] and rd["se_ratio"][2] < D.SE_BAND[1])
        row = dict(se_ratio_fails=ks, samples=len(recs), cap=caps[arm_], within_cap=ks <= caps[arm_],
                   entry=ent, entry_se_ratio=rd["se_ratio"] if rd else None)
        (counted if inside else printed_only)[arm_] = row
    s6_parts = [v["within_cap"] for v in counted.values()]
    if "S6_Pins" in g:
        out["S6"] = dict(passed=bool(g["S6_Pins"]["passed"] and all(s6_parts)), rests_on=sorted(counted),
                         counted=counted, printed_only=printed_only)
    else:  # a cell B only summary: S6 needs cell C's P-ins arm, read from the combined summary
        out["S6"] = dict(passed=None, note="no P-ins reading: S6 needs cell C GO and both cells' results (run.py combine)",
                         counted=counted, printed_only=printed_only)
    types = {}
    if "G1" in g:
        types["continuous"] = dict(gates=all(g[k]["passed"] for k in ("G1", "G2", "G3", "G4")),
                                   controls=out["controls"]["c1_C"]["shows_effect"] and out["controls"]["c2_C"]["shows_effect"])
    if "B1" in g:
        types["binary"] = dict(gates=all(g[k]["passed"] for k in ("B1", "B2", "B3", "B4", "B5")),
                               controls=out["controls"]["c1_B"]["shows_effect"])
    for t in types.values():
        t["verdict"] = "VOID (a control failed to show its effect)" if not t["controls"] else (
            "SHIP confident-fail verdicts" if t["gates"] else "NO VERDICT (a gate failed)")
    out["types"] = types
    # printed rows
    p = out["printed"]
    for name in ("C-P-ok", "C-P-mis-nopair", "C-P-qg-nopair", "C-P-mis-cate", "C-P-qg-cate", "C-P-ok2-cate",
                 "C-P-mis-att", "C-P-mis-ey1", "C-P-qg-att", "C-P-qg-ey1", "B-P-mis-nopair", "B-P-qg-nopair",
                 "L2s-P-mis"):
        recs = get(name)
        if recs:
            m, lo, hi = tint([r["readings"]["bias"][0] for r in recs])
            p[name] = dict(samples=len(recs), mean_bias=[m, lo, hi], fails=_fails(recs),
                           right_signed=sum(1 for r in recs if r["readings"]["fail"]["right_signed"]),
                           blind_note=sum(1 for r in recs if r["selection"]["yours_tied"]))
    for name in ("C-P-qg-leak", "C-P-ok-leak"):
        recs = get(name)
        if recs:
            m, lo, hi = tint([r["readings"]["bias"][0] for r in recs])
            k = sum(1 for r in recs if r["readings"]["fail"]["bias"])
            p[name] = dict(samples=len(recs), mean_bias=[m, lo, hi], U_bias_fails=k,
                           prediction_holds=bool(lo <= 0 <= hi and k <= 1))
    for cell, name in (("L2s", "L2s-P-mis"), ("B", "B-P-mis")):
        recs = get(name)
        if recs:
            k = sum(1 for r in recs if r["readings"]["fail"]["right_signed"])
            p[f"binary_detection_{cell}"] = dict(n=D.CELLS[cell][1], samples=len(recs), detected=k, cp=cp(k, len(recs)),
                                                 mean_fraction=tint([r["readings"]["bias"][0] / D.PMIS_TRUTH[cell] for r in recs]))
    for cell, names in (("L2s", ("L2s-P-mis", "L2s-P-qg")), ("B", ("B-P-mis", "B-P-qg"))):
        for name in names:
            recs = get(name)
            if len(recs) >= 3:
                ref = [r["reference"]["p1"] - r["reference"]["p0"] for r in recs]
                bias = [r["readings"]["bias"][0] for r in recs]
                p[f"reference_correlation_{name}"] = float(np.corrcoef(ref, bias)[0, 1])
    a, b = get("L2s-P-qg"), get("B-P-qg")
    if a and b:
        ma = tint([r["readings"]["bias"][0] for r in a]); mb = tint([r["readings"]["bias"][0] for r in b])
        va = np.var([r["readings"]["bias"][0] for r in a], ddof=1) / len(a)
        vb = np.var([r["readings"]["bias"][0] for r in b], ddof=1) / len(b)
        diff = mb[0] - ma[0]; h = 1.96 * float(np.sqrt(va + vb))
        p["P-qg_drift_L2"] = dict(n1000=ma, n4000=mb, difference=[diff, diff - h, diff + h])
    return out


def write(out, path_json, path_txt):
    with open(path_json, "w") as fh:
        json.dump(out, fh, indent=1, default=float)
    with open(path_txt, "w") as fh:
        fh.write(json.dumps(out, indent=1, default=float))
