"""Transcribe the amendment's predicate, delete one check at a time, and run the stated witnesses."""
import copy

M = 1 - 1e-9
CHECKS = {
    "pre-width row": lambda s: s["before_row"] == "G14.three_arm",
    "read row": lambda s: s["row"] == "G14.three_arm",
    "kind": lambda s: s["kind"] == "wald",
    "interval": lambda s: s["interval"] == "wald",
    "statistic": lambda s: s["stat"] == "difference",
    "target visit": lambda s: s["tvisit"] == 3,
    "target cause": lambda s: s["tcause"] == 0,
    "pair": lambda s: s["pair"] in (("2", "0"), ("0", "2")),
    "contributors": lambda s: s["plans"] == s["pair"],
    "node plan": lambda s: s["plan"] == s["fit_plan"],
    "membership": lambda s: s["fit_desc"] in s["plans"],
    "fit cause": lambda s: s["fcause"] is None,
    "node cause": lambda s: s["ncause"] is None,
    "cause index": lambda s: s["index"] == 0,
    "role": lambda s: s["role"] == "outcome",
    "shared": lambda s: s["shared"] is False,
    "node visit": lambda s: s["visit"] == 3,
    "fitted horizon": lambda s: s["fitted"] == 3,
    "contributor horizon": lambda s: s["fhorizon"] == 3,
    "read horizon": lambda s: s["horizon"] == 3,
    "readable": lambda s: s["unread"] is None,
    "lower bound": lambda s: not s["lower"],
    "columns above 0": lambda s: s["columns"] > 0,
    "columns to 31": lambda s: s["columns"] <= 31,
    "row minimum": lambda s: s["unit"] != "plan_rows" or s["units"] >= 348 * M,
    "event minimum": lambda s: s["unit"] != "events" or s["units"] >= 164 * M,
    "event floor": lambda s: s["unit"] != "events" or s["units"] >= 4 * s["columns"],
    "unit": lambda s: s["unit"] in ("plan_rows", "events"),
}
BASE = dict(before_row="G14.three_arm", row="G14.three_arm", kind="wald", interval="wald", stat="difference",
            tvisit=3, tcause=0, pair=("2", "0"), plans=("2", "0"), plan="arm2", fit_plan="arm2", fit_desc="2",
            fcause=None, ncause=None, index=0, role="outcome", shared=False, visit=3, fitted=3, fhorizon=3,
            horizon=3, unread=None, lower=False, columns=31, units=400.0, unit="plan_rows")
WITNESS = [dict(before_row="G14.survival"), dict(row="G14.survival"), dict(kind="bootstrap"), dict(interval="percentile"),
           dict(stat="ratio"), dict(tvisit=2), dict(tvisit=4), dict(tcause=1), dict(pair=("2", "1"), plans=("2", "1")),
           dict(pair=("1", "0"), plans=("1", "0"), fit_desc="1"), dict(pair=("2", "2"), plans=("2", "2")), dict(pair=("0", "0"), plans=("0", "0"), fit_desc="0"),
           dict(plans=("0", "2")), dict(fit_desc="1"), dict(plan="arm0"), dict(fcause="d"), dict(ncause="d"), dict(index=1),
           dict(role="hazard"), dict(shared=True), dict(visit=2), dict(visit=4), dict(visit=None), dict(fitted=2), dict(fitted=None),
           dict(fhorizon=4), dict(horizon=4), dict(unread="E"), dict(lower=True), dict(columns=32), dict(columns=0),
           dict(unit="persons"), dict(units=347.0), dict(units=200.0), dict(unit="events", units=163.0), dict(unit="events", units=160.0)]
def rule(s, skip=None):
    return all(f(s) for k, f in CHECKS.items() if k != skip)
states = [copy.deepcopy(BASE) | w for w in WITNESS]
assert rule(BASE) and rule(BASE | dict(unit="events", units=164.0)) and rule(BASE | dict(units=348 * M))
assert not any(rule(s) for s in states)
print("survivors:", [k for k in CHECKS if not any(rule(s, k) for s in states)])
