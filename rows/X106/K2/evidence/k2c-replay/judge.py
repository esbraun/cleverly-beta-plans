"""Judge the K2c-2 replay records (plan rev 3.1, tolerances steps 3 to 7).

    python judge.py tolerances DIR   # pilot.jsonl -> tolerances.json
    python judge.py near-ties DIR    # margins.jsonl + tolerances.json -> near-ties.json
    python judge.py replay DIR       # replay.jsonl + tolerances.json -> replay-verdict.json

**Tolerances.** delta for decision margins comes only from quantities at fixed decisions: the
gradient change at each solution (active-set delta, gradient units) and the CV-risk change at each
fixed candidate index or penalty (risk delta). The estimate and standard-error tolerances come only
from pilot keys whose every discrete decision agrees (selection, final step, patience stop,
derivative penalties, active sets). Each is 10 times the largest measured change, with a floor of
1e-12 so an all-zero measurement does not make every rounding a defect.

**Outcomes.** A decision flip whose built-in margin is inside delta is a near tie, reported. A flip
above delta, an active-set flip above delta, or an estimate or standard error outside tolerance on a
key whose decisions agree is REVISE. So is a key whose C-TMLE record was not captured; the margin pass
sends such a key to the replay as unmeasured.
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


def _read(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _pairs(items: list[dict[str, Any]]) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    by_key: dict[tuple[str, int, int], dict[str, dict[str, Any]]] = defaultdict(dict)
    for item in items:
        by_key[(item["study"], item["job"], item["position"])][item["arm"]] = item
    return [
        (arms["builtin"], arms["glmstar"])
        for _, arms in sorted(by_key.items())
        if "builtin" in arms and "glmstar" in arms
    ]


def _decisions(record: dict[str, Any]) -> Any:
    if record.get("type") == "CTMLESelection":
        return (record["selected"], record["final"], record["stopped_at"], _path(record))
    if record.get("type") == "CTMLEDerivativeFit":
        return tuple(tuple(p) for p in record["penalties"])
    return None


def _path(record: dict[str, Any]) -> Any:
    """The constructed path (accepted steps, candidates); absent from the margin-pass records."""
    return (
        tuple(record.get("n_steps", ())),
        tuple(tuple(p) for p in record.get("path", ())),
        tuple(record.get("labels", ())),
    )


def _measured_flip(x: dict[str, Any], y: dict[str, Any]) -> bool:
    """Whether a flip lies only in a decision whose margin the records hold: the selected
    candidate of a selection, or the penalties of a derivative fit. A flip in the final step,
    the patience stop or the path construction has no measured margin and is REVISE (the
    amendment to plan step 2 recorded in the acceptance packet)."""
    if x.get("type") == "CTMLESelection":
        return (x["final"], x["stopped_at"], _path(x)) == (y["final"], y["stopped_at"], _path(y))
    return x.get("type") == "CTMLEDerivativeFit"


def _risk_changes(a: dict[str, Any], b: dict[str, Any]) -> list[float]:
    if a.get("type") == "CTMLESelection":
        ra, rb = a["cv_risk"], b["cv_risk"]
        return [abs(x - y) for x, y in zip(ra, rb, strict=False) if math.isfinite(x) and math.isfinite(y)]
    if a.get("type") == "CTMLEDerivativeFit":
        return [
            abs(x - y)
            for sa, sb in zip(a["cv_risk"], b["cv_risk"], strict=False)
            for x, y in zip(sa, sb, strict=False)
            if math.isfinite(x) and math.isfinite(y)
        ]
    return []


def _risk_margin(record: dict[str, Any]) -> float:
    """The built-in gap between the chosen candidate and the best other one, in risk units."""
    if record.get("type") == "CTMLESelection":
        risk = record["cv_risk"]
        last = len(risk) if record["stopped_at"] is None else record["stopped_at"] + 1
        scored = [(r, i) for i, r in enumerate(risk[:last]) if math.isfinite(r)]
        chosen = risk[record["selected"]]
        others = [r for r, i in scored if i != record["selected"]]
        return min((abs(r - chosen) for r in others), default=math.inf)
    if record.get("type") == "CTMLEDerivativeFit":
        gaps = []
        for risk in record["cv_risk"]:
            finite = sorted(r for r in risk if math.isfinite(r))
            if len(finite) >= 2:
                gaps.append(finite[1] - finite[0])
        return min(gaps, default=math.inf)
    return math.inf


def _active_margin(item: dict[str, Any]) -> float:
    return min((p["min_margin"] for p in item["paths"]), default=math.inf)


def _flips(item: dict[str, Any]) -> tuple[int, float]:
    count = sum(p.get("flips", 0) for p in item["paths"])
    margin = min((p.get("flip_margin", math.inf) for p in item["paths"]), default=math.inf)
    return count, margin


def _row_changes(a: dict[str, Any], b: dict[str, Any]) -> tuple[float, float]:
    est = se = 0.0
    for ra, rb in zip(a["rows"], b["rows"], strict=True):
        for name in ("estimate", "std_error"):
            x, y = ra.get(name), rb.get(name)
            if x is None or y is None or not (math.isfinite(x) and math.isfinite(y)):
                continue
            change = abs(x - y)
            if name == "estimate":
                est = max(est, change)
            else:
                se = max(se, change)
    return est, se


def _agree(a: dict[str, Any], b: dict[str, Any]) -> bool:
    if a["error"] or b["error"] or len(a["records"]) != len(b["records"]):
        return False
    if any(_decisions(x) != _decisions(y) for x, y in zip(a["records"], b["records"], strict=True)):
        return False
    return _flips(b)[0] == 0


def tolerances(directory: Path) -> None:
    pairs = _pairs(_read(directory / "pilot.jsonl"))
    grad = prob = risk = est = se = 0.0
    agreeing = flipped = 0
    for a, b in pairs:
        for path in b["paths"]:
            grad = max(grad, path.get("grad_gap", 0.0))
            prob = max(prob, path.get("prob_gap", 0.0))
        for ra, rb in zip(a["records"], b["records"], strict=False):
            risk = max([risk, *_risk_changes(ra, rb)])
        if _agree(a, b):
            agreeing += 1
            e, s = _row_changes(a, b)
            est, se = max(est, e), max(se, s)
        else:
            flipped += 1
    fixtures = directory / "fixtures.json"
    if fixtures.exists():  # plan step 3: the larger of the fixtures and the pilot
        for entry in json.loads(fixtures.read_text()).values():
            grad = max(grad, entry["grad_gap"])
            prob = max(prob, entry["prob_gap"])
    out = {
        "fixtures": fixtures.exists(),
        "pilot_keys": len(pairs),
        "agreeing_keys": agreeing,
        "keys_with_a_flip": flipped,
        "measured": {"gradient": grad, "probability": prob, "risk": risk, "estimate": est, "std_error": se},
        "delta_active": max(FACTOR * grad, FLOOR),
        "delta_risk": max(FACTOR * risk, FLOOR),
        "tolerance_estimate": max(FACTOR * est, FLOOR),
        "tolerance_std_error": max(FACTOR * se, FLOOR),
        "rule": __doc__.split("**Tolerances.**")[1].split("**Outcomes.**")[0].strip(),
    }
    (directory / "tolerances.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def near_ties(directory: Path) -> None:
    tol = json.loads((directory / "tolerances.json").read_text())
    keys, counts, unmeasured = [], defaultdict(int), 0
    for item in _read(directory / "margins.jsonl"):
        counts[item["study"]] += 1
        missing = any("error" in r for r in item["records"])
        unmeasured += missing
        risk = min((_risk_margin(r) for r in item["records"]), default=math.inf)
        active = _active_margin(item)
        if missing or risk <= tol["delta_risk"] or active <= tol["delta_active"]:
            keys.append([item["study"], item["job"], item["position"]])
    out = {"margin_keys": dict(counts), "near_ties": len(keys), "unmeasured": unmeasured, "keys": keys}
    (directory / "near-ties.json").write_text(json.dumps(out, indent=1))
    print({k: v for k, v in out.items() if k != "keys"})


def replay(directory: Path) -> None:
    tol = json.loads((directory / "tolerances.json").read_text())
    verdicts = []
    for a, b in _pairs(_read(directory / "replay.jsonl")):
        entry: dict[str, Any] = {"study": a["study"], "cell": a["cell"], "replicate": a["replicate"]}
        if a["error"] or b["error"]:
            entry["outcome"] = "same_refusal" if a["error"] == b["error"] else "REVISE"
            entry["errors"] = [a["error"], b["error"]]
            verdicts.append(entry)
            continue
        if any("error" in r for r in (*a["records"], *b["records"])):
            entry["outcome"] = "REVISE"
            entry["reason"] = "a C-TMLE record was not captured, so its decisions were not compared"
            verdicts.append(entry)
            continue
        if len(a["records"]) != len(b["records"]):
            entry["outcome"] = "REVISE"
            entry["reason"] = "the arms returned different numbers of C-TMLE records"
            verdicts.append(entry)
            continue
        flips = [
            (_decisions(x), _decisions(y), _risk_margin(x) if _measured_flip(x, y) else math.inf)
            for x, y in zip(a["records"], b["records"], strict=True)
            if _decisions(x) != _decisions(y)
        ]
        count, flip_margin = _flips(b)
        entry["active_flips"] = count
        if flips or count:
            margin = min([*(m for _, _, m in flips), math.inf])
            inside = (not flips or margin <= tol["delta_risk"]) and (
                count == 0 or flip_margin <= tol["delta_active"]
            )
            entry["outcome"] = "near_tie" if inside else "REVISE"
            entry["decision_flips"] = [[str(x), str(y), m] for x, y, m in flips]
            entry["flip_margin"] = flip_margin
        else:
            e, s = _row_changes(a, b)
            entry.update(estimate_change=e, std_error_change=s)
            ok = e <= tol["tolerance_estimate"] and s <= tol["tolerance_std_error"]
            entry["outcome"] = "agree" if ok else "REVISE"
        verdicts.append(entry)
    tally: dict[str, int] = defaultdict(int)
    for v in verdicts:
        tally[v["outcome"]] += 1
    out = {"keys": len(verdicts), "outcomes": dict(tally), "verdicts": verdicts}
    (directory / "replay-verdict.json").write_text(json.dumps(out, indent=1))
    print({k: v for k, v in out.items() if k != "verdicts"})


if __name__ == "__main__":
    command, directory = sys.argv[1], Path(sys.argv[2])
    {"tolerances": tolerances, "near-ties": near_ties, "replay": replay}[command](directory)
