"""Read the separate X314 route diagnostic. No fits or acceptance decision.

The driver authenticates each role, source and checkpoint. A complete report
means the keys and inputs pair. It says nothing about availability, support,
the cause of a refusal or whether a changed output is acceptable.
"""

import math
import re
from itertools import combinations

from route_capture import BANDS, KINDS, TARGETS

_ROLES = ("R", "D", "C")
_HASHES = ("input_hash", "truth_hash", "config_hash", "fold_hash", "prediction_hash")
_QUALIFICATIONS = ("status", "supplies_inference", "support", "band_support",
                   "band_member", "band_omission")
_EXCLUSIONS = ("node", "withheld")
_FAMILY = ("constant_arm", "too_few_members", "fit_inference", "t_reference",
           "known_regime", "out_of_range", "jackknife")


def _require(condition, field):
    if not condition:
        raise ValueError(f"invalid route record field {field}")


def _fields(obj, names):
    _require(type(obj) is dict and obj.keys() == set(names), f"schema {names}")


def _text(value):
    return type(value) is str and bool(value.strip())


def _digest(value):
    return type(value) is str and re.fullmatch("[a-f0-9]{64}", value) is not None


def _numeric(value):
    return value is None or (type(value) is float and math.isfinite(value))


def _check_target(row):
    _fields(row, ("psi", "se", "ci", "band", *_QUALIFICATIONS))
    for field in ("psi", "se"):
        _require(_numeric(row[field]), field)
    for field in ("ci", "band"):
        pair = row[field]
        if pair is not None:
            _require(type(pair) is list and len(pair) == 2 and
                     all(x is not None and _numeric(x) for x in pair), field)
    for field in ("status", "support"):
        _require(_text(row[field]), field)
    _require(row["band_support"] is None or _text(row["band_support"]), "band_support")
    _require(type(row["band_member"]) is bool, "band_member")
    _require(row["band_omission"] in (None, "disabled", "unexplained", *_EXCLUSIONS, *_FAMILY),
             "band_omission")
    _require(type(row["supplies_inference"]) is bool, "supplies_inference")


def validate(record, kind, i):
    """Check the wire format. Missing requested outputs are data, never retry cues."""
    _fields(record, ("sc", "i", *_HASHES, "warnings", "error", "targets", "exits", "scores",
                     "band_names"))
    names = record["band_names"]
    _require(type(names) is list and all(map(_text, names)) and names == sorted(set(names)),
             "band_names")
    _require(kind in KINDS and record["sc"] == kind, "sc")
    _require(type(record["i"]) is int and record["i"] == i and 0 <= i < 40, "i")
    error = record["error"]
    for field in _HASHES:
        if error is not None and record[field] is None:
            continue
        _require(_digest(record[field]), field)
    for field in ("warnings", "exits", "scores"):
        _require(type(record[field]) is list, field)
    for warn in record["warnings"]:
        _fields(warn, ("category", "message_hash"))
        _require(_text(warn["category"]) and _digest(warn["message_hash"]), "warning")
    targets = record["targets"]
    _require(type(targets) is dict and all(map(_text, targets)), "targets")
    if error is not None:
        context = ("reason", "step", "component", "equation")
        _fields(error, ("category", "message_hash", *context, "scale", "score"))
        _require(_text(error["category"]) and _digest(error["message_hash"]), "error")
        for field in context:
            _require(error[field] is None or _text(error[field]), field)
        for field in ("scale", "score"):
            value = error[field]
            _require(_numeric(value) or (type(value) is list and all(map(_numeric, value))), field)
        _require(not targets and not names and not record["exits"] and not record["scores"], "refusal")
        return
    for row in targets.values():
        _check_target(row)
    _require(record["exits"] and record["scores"], "returned diagnostics")
    for row in record["exits"]:
        _fields(row, ("name", "exit", "conv"))
        _require(_text(row["name"]) and type(row["conv"]) is bool, "convergence")
        _require(row["exit"] in ("tolerance", "stall", "cap"), "exit")
    for row in record["scores"]:
        _fields(row, ("name", "kind", "score", "threshold", "failure"))
        _require(_text(row["name"]) and _text(row["kind"]), "score identity")
        _require(_numeric(row["score"]) and _numeric(row["threshold"]), "score values")
        _require(type(row["failure"]) is bool, "score failure")


def _outputs(kind):
    fields = ("psi", "supplies_inference", "se", "ci")
    return (*fields, "band") if kind in BANDS else fields


def _available(row, field):
    """Read public outputs separately. Qualification changes are recorded apart."""
    if row is None or row[field] is None:
        return False
    if field == "psi":
        return True
    # An identity band can include out_of_range_plugin even when the
    # marginal SE and CI are withheld (inference.multiplier.band_member).
    if field != "band" and not row["supplies_inference"]:
        return False
    if field == "supplies_inference":
        return True
    if field == "se":
        return row[field] > 0
    lower, upper = row[field]
    return lower < upper and (row["psi"] is None or lower <= row["psi"] <= upper)


def _keys(indices):
    return {"count": len(indices), "keys": sorted(indices)}


def _counts(kind, keys, before, after=None):
    """Union of individual losses, even on a key already missing another output."""
    union = set()

    def count(test):
        if after is None:
            selected = {i for i in keys if not test(before[i])}
        else:
            selected = {i for i in keys if test(before[i]) and not test(after[i])}
        union.update(selected)
        return _keys(selected)

    fit = count(lambda rec: rec["error"] is None)
    targets = {}
    for name in TARGETS[kind]:
        targets[name] = {}
        for field in _outputs(kind):
            targets[name][field] = count(
                lambda rec: _available(rec["targets"].get(name), field)
            )
    return dict(fit=fit, targets=targets, union=_keys(union))


def _band_defect(kind, names, name, row):
    present = name in names
    if present != (row["band"] is not None) or present != (row["band_support"] is not None):
        return True
    reason = row["band_omission"]
    if kind not in BANDS:
        return present or reason != "disabled"
    if present:
        return not row["band_member"] or reason is not None or not _available(row, "band")
    if not row["band_member"]:
        return reason not in _EXCLUSIONS
    return bool(names) or reason not in _FAMILY


def _role(kind, rows, expected):
    anomalies = {}
    omissions = {}
    for i, rec in rows.items():
        if rec["error"] is not None:
            continue
        returned = rec["targets"]
        missing = sorted(set(TARGETS[kind]) - returned.keys())
        extra = sorted(returned.keys() - set(TARGETS[kind]))
        names = set(rec["band_names"])
        bands = names - returned.keys()
        bands.update(name for name, row in returned.items() if _band_defect(kind, names, name, row))
        if len(names) == 1:
            bands.update(names)
        if missing or extra or bands:
            anomalies[i] = dict(missing=missing, extra=extra, unexpected_band_metadata=sorted(bands))
        if kind in BANDS:
            absent = {name: row["band_omission"] for name, row in returned.items()
                      if row["band"] is None}
            if absent:
                omissions[i] = absent
    return dict(
        missing_keys=_keys(expected - rows.keys()),
        unavailable=_counts(kind, rows, rows),
        target_discrepancies=anomalies,
        band_omissions=omissions,
        refusals={i: r["error"] for i, r in rows.items() if r["error"] is not None},
        warnings={i: r["warnings"] for i, r in rows.items() if r["warnings"]},
        exits={i: r["exits"] for i, r in rows.items()},
        score_failures={i: [s for s in r["scores"] if s["failure"]]
                        for i, r in rows.items() if any(s["failure"] for s in r["scores"])},
    )


def _pair(kind, before, after):
    common = before.keys() & after.keys()
    unverified = {}
    for i in sorted(common):
        fields = [f for f in _HASHES if before[i][f] is None or before[i][f] != after[i][f]]
        if fields:
            unverified[i] = fields
    paired = common - unverified.keys()
    changes = {}
    for i in sorted(paired):
        x, y = before[i], after[i]
        diff = [field for field in ("error", "warnings", "exits", "scores", "band_names")
                if x[field] != y[field]]
        values = {}
        qualifications = {}
        for name in sorted(x["targets"].keys() | y["targets"].keys()):
            a, b = x["targets"].get(name, {}), y["targets"].get(name, {})
            changed = [f for f in ("psi", "se", "ci", "band") if a.get(f) != b.get(f)]
            if changed:
                values[name] = changed
            transition = {f: [a.get(f), b.get(f)] for f in _QUALIFICATIONS
                          if a.get(f) != b.get(f)}
            if transition:
                qualifications[name] = transition
        if diff or values or qualifications:
            changes[i] = dict(fields=diff, values=values, qualifications=qualifications)
    return dict(
        paired=_keys(paired),
        exit_transitions={i: [before[i]["exits"], after[i]["exits"]]
                          for i in sorted(paired) if before[i]["exits"] != after[i]["exits"]},
        unverified=unverified,
        losses=_counts(kind, paired, before, after),
        gains=_counts(kind, paired, after, before),
        # Early aborts may lack fold/prediction hashes. Preserve every apparent
        # loss on these keys without counting it as a verified comparison.
        unverified_losses=_counts(kind, unverified, before, after),
        unverified_gains=_counts(kind, unverified, after, before),
        changes=changes,
    )


def compare(records, draws=40):
    """Join by (kind, index), retaining absent keys. Never choose between duplicates."""
    _require(type(draws) is int and draws in (2, 40), "draws")
    _fields(records, _ROLES)
    expected = set(range(draws))
    index = {kind: {role: {} for role in _ROLES} for kind in KINDS}
    for role in _ROLES:
        for record in records[role]:
            _require(type(record) is dict, "record")
            kind, i = record.get("sc"), record.get("i")
            validate(record, kind, i)
            _require(i in expected, "index outside schedule")
            if i in index[kind][role]:
                raise ValueError(f"duplicate route key {role} {kind} {i}")
            index[kind][role][i] = record

    routes = {}
    complete = True
    shape_defects = False
    review = False
    for kind, data in index.items():
        roles = {role: _role(kind, rows, expected) for role, rows in data.items()}
        pairs = {f"{a}_to_{b}": _pair(kind, data[a], data[b])
                 for a, b in combinations(_ROLES, 2)}
        triples = expected.intersection(*(pair["paired"]["keys"] for pair in pairs.values()))
        complete &= triples == expected
        shape_defects |= any(r["target_discrepancies"] for r in roles.values())
        review |= any(r["unavailable"]["union"]["count"] or r["target_discrepancies"]
                      or r["warnings"] or r["score_failures"] for r in roles.values())
        review |= any(p["changes"] for p in pairs.values())
        review |= any(not row["conv"] for r in roles.values()
                      for exits in r["exits"].values() for row in exits)
        routes[kind] = dict(verified_triples=_keys(triples), roles=roles, pairs=pairs)
    return dict(draws_per_kind=draws, complete=complete, shape_defects=shape_defects,
                requires_review=review or not complete, routes=routes)
