"""Judge the K2d replay (plan rev 3.1, Mode and replay rule, items 3 to 6).

    python judge.py tolerances DIR   # pilot-{baseline,candidate}.jsonl (+ fixtures.json) -> tolerances.json
    python judge.py replay DIR       # replay-{baseline,candidate}.jsonl + tolerances.json -> replay-verdict.json

**Tolerances.** Each delta and each tolerance is 10 times the largest change measured on the pilot
(and the fixtures, when ``fixtures.json`` is present), with a floor of 1e-12. Delta comes only
from quantities at fixed decisions: the in-call gradient change (``delta_active``, gradient
units), the in-call probability change (``delta_probability``) and the CV-risk change at each
fixed candidate index or penalty (``delta_risk``). The row tolerances (one per float column, the
estimate and standard error among them) come only from pilot keys whose every decision agrees.
Each declared tolerance is capped by K2c's declared tolerance for the same quantity; a tolerance
above its cap stops the judge (REVISE before the replay). The candidate blobs are recorded, and
the replay is refused if its candidate blobs differ.

**Outcomes.** See ``replay``: ``agree``, ``explained`` (tier two), ``near_tie`` (with or without a
recorded output that moved, which decides regeneration) and ``REVISE``.
"""

from __future__ import annotations

import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

FACTOR = 10.0
FLOOR = 1e-12
Z_CRIT = 1.959963984540054
#: K2c's declared tolerances (evidence/k2c-replay/pilot/tolerances.json), the caps.
CAPS = {
    "delta_active": 1.021184961776574e-09,
    "delta_risk": 4.503363015828654e-08,
    "delta_probability": 10 * 6.562058119108372e-10,
    "estimate": 1.1234957408845503e-09,
    "std_error": 2.980948821118545e-11,
}
#: Tier two of the estimate and SE tolerance (plan item 6).
TIER_TWO = 1e-6
#: Row columns that are labels, compared exactly and used to align rows.
LABELS = ("estimand", "scenario", "cell", "property", "role")
#: Indicator columns. In option-patience, ``covered`` holds a decision or an exact-equality
#: reading for some cells (``option_patience_properties.py:245-257``); the judge treats every
#: option-patience indicator flip with no record flip as REVISE, the conservative side.
INTERVAL = {"covered": ("estimate", "std_error"), "tmle_covered": ("tmle_estimate", "tmle_std_error")}
#: The interval bounds a row records for each indicator; without them the judge uses
#: estimate +- z SE (implementation review finding 3).
BOUNDS = {"covered": ("ci_lower", "ci_upper"), "tmle_covered": ("tmle_ci_lower", "tmle_ci_upper")}
REJECTION = {"rejected": ("estimate", "std_error")}
DECISION_STUDIES = {"option-patience"}


def _read(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _pairs(directory: Path, command: str) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    base = {(i["study"], i["job"], i["position"]): i for i in _read(directory / f"{command}-baseline.jsonl")}
    cand = {(i["study"], i["job"], i["position"]): i for i in _read(directory / f"{command}-candidate.jsonl")}
    missing = sorted(set(base) ^ set(cand))
    if missing:
        raise SystemExit(f"{len(missing)} keys are on one arm only, for example {missing[:3]}")
    return [(base[k], cand[k]) for k in sorted(base)]


def _path(record: dict[str, Any]) -> Any:
    return (
        tuple(record.get("n_steps", ())),
        tuple(tuple(p) for p in record.get("path", ())),
        tuple(record.get("labels", ())),
    )


def decisions(record: dict[str, Any]) -> Any:
    if record.get("type") == "CTMLESelection":
        return (record["selected"], record["final"], record["stopped_at"], _path(record))
    if record.get("type") == "CTMLEDerivativeFit":
        return tuple(tuple(p) for p in record["penalties"])
    return None


def measured_flip(x: dict[str, Any], y: dict[str, Any]) -> bool:
    """A flip only in a decision whose margin the records hold (K2c ``_measured_flip``)."""
    if x.get("type") == "CTMLESelection":
        return (x["final"], x["stopped_at"], _path(x)) == (y["final"], y["stopped_at"], _path(y))
    return x.get("type") == "CTMLEDerivativeFit"


def risk_changes(a: dict[str, Any], b: dict[str, Any]) -> list[float]:
    if a.get("type") == "CTMLESelection":
        pairs = zip(a["cv_risk"], b["cv_risk"], strict=False)
    elif a.get("type") == "CTMLEDerivativeFit":
        pairs = (p for sa, sb in zip(a["cv_risk"], b["cv_risk"], strict=False) for p in zip(sa, sb, strict=False))
    else:
        return []
    return [abs(x - y) for x, y in pairs if math.isfinite(x) and math.isfinite(y)]


def risk_margin(record: dict[str, Any]) -> float:
    """The baseline gap between the chosen candidate and the best other one, in risk units."""
    if record.get("type") == "CTMLESelection":
        risk = record["cv_risk"]
        last = len(risk) if record["stopped_at"] is None else record["stopped_at"] + 1
        chosen = risk[record["selected"]]
        others = [r for i, r in enumerate(risk[:last]) if math.isfinite(r) and i != record["selected"]]
        return min((abs(r - chosen) for r in others), default=math.inf)
    if record.get("type") == "CTMLEDerivativeFit":
        gaps = []
        for risk in record["cv_risk"]:
            finite = sorted(r for r in risk if math.isfinite(r))
            if len(finite) >= 2:
                gaps.append(finite[1] - finite[0])
        return min(gaps, default=math.inf)
    return math.inf


def _in_call(item: dict[str, Any]) -> dict[str, Any]:
    """The candidate's in-call measurements: flips, refusal mismatches, unmeasured calls."""
    paths = item["paths"]
    return {
        "flips": sum(p.get("flips", 0) for p in paths),
        "flip_margin": min((p.get("flip_margin", math.inf) for p in paths), default=math.inf),
        "refusal_mismatches": sum(bool(p.get("refusal_mismatch")) for p in paths),
        "unmeasured": sum("measure_error" in p for p in paths) + (item["calls"] != len(paths))
        + int(item.get("bypassed", 0)),
        "prob_gap": max((p.get("prob_gap", 0.0) for p in paths), default=0.0),
        "grad_gap": max((p.get("grad_gap", 0.0) for p in paths), default=0.0),
    }


def _is_float(value: Any) -> bool:
    return isinstance(value, float)


def _finite(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _row_label(row: dict[str, Any]) -> tuple[Any, ...]:
    return tuple(row.get(k) for k in LABELS)


def _float_changes(a: dict[str, Any], b: dict[str, Any]) -> dict[str, float]:
    """The largest change of each float column over the key's aligned rows (NaN on both sides
    matches; NaN on one side is infinite)."""
    out: dict[str, float] = defaultdict(float)
    for ra, rb in zip(a["rows"], b["rows"], strict=True):
        for name, x in ra.items():
            y = rb.get(name)
            if not (_is_float(x) or _is_float(y)) or name in LABELS:
                continue
            if x is None or y is None:
                change = 0.0 if x is y else math.inf
            elif math.isnan(x) and math.isnan(y):
                change = 0.0
            elif math.isnan(x) or math.isnan(y):
                change = math.inf
            else:
                change = abs(x - y)
            out[name] = max(out[name], change)
    return dict(out)


def _agree(a: dict[str, Any], b: dict[str, Any]) -> bool:
    if a["error"] or b["error"] or len(a["records"]) != len(b["records"]):
        return False
    if any(decisions(x) != decisions(y) for x, y in zip(a["records"], b["records"], strict=True)):
        return False
    if len(a["rows"]) != len(b["rows"]):
        return False
    for ra, rb in zip(a["rows"], b["rows"], strict=True):
        if _row_label(ra) != _row_label(rb) or set(ra) != set(rb):
            return False
        if any(ra[n] != rb[n] for n in ra if not (_is_float(ra[n]) or _is_float(rb[n]))):
            return False
    calls = _in_call(b)
    return calls["flips"] == 0 and calls["refusal_mismatches"] == 0 and calls["unmeasured"] == 0


#: Standard-error columns take K2c's SE cap; every other float column takes its estimate cap
#: (implementation review finding 4: no column tolerance is uncapped).
SE_COLUMNS = ("std_error", "tmle_std_error")


def _column_cap(name: str) -> float:
    return CAPS["std_error"] if name in SE_COLUMNS else CAPS["estimate"]


def _blobs(directory: Path, command: str) -> dict[str, str]:
    env = json.loads((directory / f"{command}-candidate-environment.json").read_text())
    return env["blobs"]


def tolerances(directory: Path) -> None:
    pairs = _pairs(directory, "pilot")
    grad = prob = risk = 0.0
    columns: dict[str, float] = defaultdict(float)
    agreeing = flipped = 0
    for a, b in pairs:
        if _agree(a, b):  # every delta and tolerance comes from keys at fixed decisions
            calls = _in_call(b)
            grad, prob = max(grad, calls["grad_gap"]), max(prob, calls["prob_gap"])
            for ra, rb in zip(a["records"], b["records"], strict=True):
                risk = max([risk, *risk_changes(ra, rb)])
            agreeing += 1
            for name, change in _float_changes(a, b).items():
                columns[name] = max(columns[name], change)
        else:
            flipped += 1
    fixtures = directory / "fixtures.json"
    if fixtures.exists():
        for entry in json.loads(fixtures.read_text()).values():
            grad, prob = max(grad, entry["grad_gap"]), max(prob, entry["prob_gap"])
    declared = {
        "delta_active": max(FACTOR * grad, FLOOR),
        "delta_probability": max(FACTOR * prob, FLOOR),
        "delta_risk": max(FACTOR * risk, FLOOR),
        "columns": {name: max(FACTOR * change, FLOOR) for name, change in sorted(columns.items())},
    }
    over = [name for name in ("delta_active", "delta_risk", "delta_probability") if declared[name] > CAPS[name]]
    over += [name for name, value in declared["columns"].items() if value > _column_cap(name)]
    out = {
        "fixtures": fixtures.exists(),
        "pilot_keys": len(pairs),
        "agreeing_keys": agreeing,
        "keys_with_a_flip_or_mismatch": flipped,
        "measured": {"gradient": grad, "probability": prob, "risk": risk, "columns": dict(columns)},
        **declared,
        "tolerance_estimate": declared["columns"].get("estimate", FLOOR),
        "tolerance_std_error": declared["columns"].get("std_error", FLOOR),
        "caps": CAPS,
        "column_caps": {name: _column_cap(name) for name in declared["columns"]},
        "over_cap": over,
        "candidate_blobs": _blobs(directory, "pilot"),
        "rule": __doc__.split("**Tolerances.**")[1].split("**Outcomes.**")[0].strip(),
    }
    (directory / "tolerances.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "rule"}, indent=1))
    if over:
        raise SystemExit(f"REVISE before the replay: declared tolerance above its K2c cap: {over}")


def _indicator_flip(
    study: str, name: str, ra: dict[str, Any], tol: dict[str, Any]
) -> str:
    """The class of a flipped indicator with no record flip: ``near_tie`` or ``REVISE``."""
    if study in DECISION_STUDIES:
        return "REVISE"
    columns = tol["columns"]
    if name in INTERVAL:
        est, se = INTERVAL[name]
        lower, upper = BOUNDS[name]
        low, high, truth = ra.get(lower), ra.get(upper), ra.get("truth")
        if truth is None or not math.isfinite(truth):
            return "REVISE"
        if _finite(low) and _finite(high):
            margin = min(abs(truth - low), abs(truth - high))
            allowed = max(columns.get(lower, FLOOR), columns.get(upper, FLOOR))
            return "near_tie" if margin <= allowed else "REVISE"
        estimate, std_error = ra.get(est), ra.get(se)
        if not (_finite(estimate) and _finite(std_error)):
            return "REVISE"
        low, high = estimate - Z_CRIT * std_error, estimate + Z_CRIT * std_error
        margin = min(abs(truth - low), abs(truth - high))
    elif name in REJECTION:
        est, se = REJECTION[name]
        estimate, std_error = ra.get(est), ra.get(se)
        if estimate is None or not std_error:
            return "REVISE"
        margin = abs(abs(estimate / std_error) - Z_CRIT) * std_error
    else:
        return "REVISE"
    allowed = columns.get(est, FLOOR) + Z_CRIT * columns.get(se, FLOOR)
    return "near_tie" if margin <= allowed else "REVISE"


def replay(directory: Path) -> None:
    tol = json.loads((directory / "tolerances.json").read_text())
    blobs = _blobs(directory, "replay")
    if blobs != tol["candidate_blobs"]:
        raise SystemExit("the replay's candidate solver files differ from the tolerances' (plan item 4)")
    verdicts = []
    for a, b in _pairs(directory, "replay"):
        entry: dict[str, Any] = {"study": a["study"], "job": a["job"], "position": a["position"],
                                 "cell": a["cell"], "replicate": a["replicate"]}
        calls = _in_call(b)
        entry.update(active_flips=calls["flips"], flip_margin=calls["flip_margin"])
        reasons: list[str] = []
        if a["error"] or b["error"]:
            entry["errors"] = [a["error"], b["error"]]
            clean = calls["refusal_mismatches"] == 0 and calls["unmeasured"] == 0
            entry["outcome"] = "same_refusal" if a["error"] == b["error"] and clean else "REVISE"
            verdicts.append(entry)
            continue
        if any("error" in r for r in (*a["records"], *b["records"])):
            reasons.append("a C-TMLE record was not captured")
        if len(a["records"]) != len(b["records"]):
            reasons.append("different numbers of C-TMLE records")
        if len(a["rows"]) != len(b["rows"]):
            reasons.append("different numbers of rows")
        elif any(_row_label(x) != _row_label(y) for x, y in zip(a["rows"], b["rows"], strict=True)):
            reasons.append("row labels differ")
        elif any(set(x) != set(y) for x, y in zip(a["rows"], b["rows"], strict=True)):
            reasons.append("row columns differ")
        if calls["refusal_mismatches"]:
            reasons.append("a path call refused on one solver only")
        if calls["unmeasured"]:
            reasons.append("an unmeasured path call")
        if reasons:
            entry.update(outcome="REVISE", reasons=reasons)
            verdicts.append(entry)
            continue
        flips = [
            (decisions(x), decisions(y), risk_margin(x) if measured_flip(x, y) else math.inf)
            for x, y in zip(a["records"], b["records"], strict=True)
            if decisions(x) != decisions(y)
        ]
        moved: list[str] = [f"record {x} -> {y}" for x, y, _ in flips]
        indicator: list[str] = []
        exact_changes: list[str] = []
        for ra, rb in zip(a["rows"], b["rows"], strict=True):
            for name, x in ra.items():
                y = rb.get(name)
                if name in LABELS or _is_float(x) or _is_float(y):
                    continue
                if x != y:
                    if name in INTERVAL or name in REJECTION:
                        indicator.append(name if flips else _indicator_flip(a["study"], name, ra, tol) + ":" + name)
                    else:
                        exact_changes.append(name)
        changes = _float_changes(a, b)
        over = {
            n: c for n, c in changes.items() if c > tol["columns"].get(n, FLOOR)
        }
        entry.update(float_changes=changes)
        if exact_changes:
            entry.update(outcome="REVISE", reasons=[f"exact columns changed: {sorted(set(exact_changes))}"])
            verdicts.append(entry)
            continue
        revise_indicators = [i for i in indicator if i.startswith("REVISE:")]
        if flips or calls["flips"] or indicator:
            margin = min([*(m for _, _, m in flips), math.inf])
            inside = (
                (not flips or margin <= tol["delta_risk"])
                and (calls["flips"] == 0 or calls["flip_margin"] <= tol["delta_active"])
                and not revise_indicators
            )
            recorded_moved = bool(flips or indicator or over)
            entry.update(
                outcome="near_tie" if inside else "REVISE",
                regenerate=bool(inside and recorded_moved),
                decision_flips=[[str(x), str(y), m] for x, y, m in flips],
                indicator_flips=indicator,
                moved=moved,
            )
            verdicts.append(entry)
            continue
        if not over:
            entry["outcome"] = "agree"
        else:
            explained = (
                calls["prob_gap"] <= tol["delta_probability"]
                and calls["grad_gap"] <= tol["delta_active"]
                and all(_tier_two(n, a, b) for n in over)
            )
            entry.update(outcome="explained" if explained else "REVISE", over_tolerance=over)
        verdicts.append(entry)
    tally: dict[str, int] = defaultdict(int)
    for v in verdicts:
        tally[v["outcome"]] += 1
    regenerate = sorted({v["study"] for v in verdicts if v.get("regenerate")})
    out = {"keys": len(verdicts), "outcomes": dict(tally), "regenerate": regenerate, "verdicts": verdicts}
    (directory / "replay-verdict.json").write_text(json.dumps(out, indent=1))
    print({k: v for k, v in out.items() if k != "verdicts"})


#: Tier-two bounds in units of the row's baseline SE (plan item 6, as amended after the
#: implementation review): an estimate-like column may move by 1e-6 SE; an interval bound,
#: a function of the estimate and the SE, by (1 + z) 1e-6 SE.
TIER_TWO_SE_UNITS = {"estimate": 1.0, "inference_estimate": 1.0, "ci_lower": 1.0 + Z_CRIT, "ci_upper": 1.0 + Z_CRIT,
                     "tmle_estimate": 1.0, "tmle_ci_lower": 1.0 + Z_CRIT, "tmle_ci_upper": 1.0 + Z_CRIT}


def _tier_two(name: str, a: dict[str, Any], b: dict[str, Any]) -> bool:
    """Tier two: an estimate-like change within its multiple of 1e-6 of the row's baseline SE,
    an SE change at most 1e-6 relative; any other float column is held to tier one. A value
    missing, None or NaN on one arm only, or a row with no finite positive SE, fails."""
    for ra, rb in zip(a["rows"], b["rows"], strict=True):
        x, y = ra.get(name), rb.get(name)
        if x is None and y is None:
            continue
        if not (_is_float(x) and _is_float(y)):
            return False
        if math.isnan(x) and math.isnan(y):
            continue
        if not (math.isfinite(x) and math.isfinite(y)):
            return False
        if name in TIER_TWO_SE_UNITS:
            if name == "inference_estimate" and ra.get("inference_scale") not in (None, "identity"):
                return False  # the SE bound holds on the identity scale only
            se = ra.get("tmle_std_error" if name.startswith("tmle_") else "std_error")
            if not (_finite(se) and se > 0.0):
                return False
            if not abs(x - y) <= TIER_TWO_SE_UNITS[name] * TIER_TWO * se:
                return False
        elif name in SE_COLUMNS:
            if not abs(x - y) <= TIER_TWO * abs(x):
                return False
        else:
            return False
    return True


if __name__ == "__main__":
    command, directory = sys.argv[1], Path(sys.argv[2])
    {"tolerances": tolerances, "replay": replay}[command](directory)
