"""Negative controls on an existing *development* rehearsal. No final inputs."""

import math
import sys
from copy import deepcopy
from dataclasses import replace
from functools import partial
from unittest.mock import patch

import numpy as np
import pandas as pd
from cleverly.inference import make_estimate
from comparator import (
    Counter,
    InfrastructureError,
    Path,
    check_fit,
    compare_rows,
    gaps,
    preflight,
    read,
    validate,
)
from expected import name
from schedule import RUNS, a_seed, b_seed, index_list

folder = Path(sys.argv[1])
request = read((folder / "request.json").read_text())
assert request["mode"] == "dev"
nonce = request["nonce"]


def fail(label, callback, error=AssertionError):
    try:
        callback()
    except error:
        print(label, "rejected", flush=True)
    else:
        raise AssertionError(label + " survived")


def read_triple(method, index=0):
    prefixes = [folder / f"{method}-0-{run}" for run in RUNS]
    manifests = [read(p.with_suffix(".json").read_text()) for p in prefixes]
    rows = []
    for p in prefixes:
        with p.with_suffix(".jsonl").open() as f:
            for line in f:
                row = read(line)
                if row["index"] == index:
                    rows.append(row)
                    break
            else:
                raise AssertionError(index)
    return manifests, rows


method = "iterated_mean"
manifests, normal = read_triple(method)
preflight(manifests)
for label in ("host", "cpu", "kernel", "resolved", "threads", "features"):
    m = deepcopy(manifests)
    for phase in ("before", "after"):
        a = m[1][phase]
        if label == "resolved":
            next(p for p in a["pools"] if p["user_api"] == "blas")["architecture"] = (
                "other"
            )
        elif label == "kernel":
            del a[label]
        elif label == "threads":
            a["pools"][0]["num_threads"] = 2
        else:
            a[label] = "other"
    fail(label, partial(preflight, m), InfrastructureError)


def check(rows, i=0, nonce=nonce, method=method):
    compare_rows(rows, method, 0, i, nonce, "dev", Counter(), Counter())


check(normal)
fail("empty", lambda: check([]))
fail("duplicate index", lambda: check(normal, i=1))
fail("stale nonce", lambda: check(normal, nonce="stale"))
fail("exclusive file", lambda: (folder / "request.json").open("x"), FileExistsError)
for defect in (
    "skip hook",
    "leak hook",
    "paired errors",
    "table",
    "NaN",
    "sign",
    "mutation",
    "same object",
    "lost label",
    "wrong status",
    "missing df",
    "missing key",
    "generator",
    "missing column",
    "common bad weights",
    "moved plan",
    "B4",
):
    rows = deepcopy(normal)
    fit = rows[2]["causes"]
    hook = fit["hooks"][0]
    e = next(iter(fit["estimates"].values()))
    if defect == "skip hook":
        fit["hooks"] = []
    elif defect == "leak hook":
        rows[2]["any"]["hooks"].append(hook)
    elif defect == "paired errors":
        for row in rows:
            row["causes"] = {"error": "same"}
    elif defect == "table":
        fit["tables"] = []
    elif defect == "NaN":
        e["psi"] = float("nan")
    elif defect == "sign":
        for obj in [hook["records"], *fit["records"]]:
            next(iter(obj.values()))[0][3] *= -1
    elif defect == "mutation":
        hook["after"] = "0" * 64
    elif defect == "same object":
        fit["functions"]["T"]["off"] = fit["functions"]["T"]["on"]
    elif defect == "lost label":
        del e["label"]
    elif defect == "wrong status":
        fit["functions"]["T"]["on"] = fit["functions"]["T"]["off"]
    elif defect == "missing df":
        del e["dfs"]["design_df"]
    elif defect == "missing key":
        fit["functions"].pop("probe3")
    elif defect == "generator":
        rows[2]["input"]["seed"][0] += 1
    elif defect == "missing column":
        fit["tables"][1]["fields"].remove("std_err")
    elif defect == "common bad weights":
        for row in rows:
            for tag in ("causes", "any"):
                row[tag]["weights"] = row[tag]["treatment"]
    elif defect == "moved plan":
        fit["plans"]["ctl"] = fit["plans"][rows[2]["input"]["label"]]
    elif defect == "B4":
        rows[2]["any"]["functions"]["T"]["on"]["shown"] = True
    fail(defect, partial(check, rows), (AssertionError, KeyError, ValueError))
e = normal[0]["causes"]["functions"]["T"]["off"]
for label, engine, se, gap in (
    ("hazard point", "hazard", 1.0, 1.1e-9),
    ("zero SE", "iterated_mean", 0.0, 1e-15),
    ("relative", "iterated_mean", 1e-5, 1e-13),
):
    a = dict(e, se=se)
    fail(label, partial(gaps, engine, a, dict(a, psi=a["psi"] + gap), Counter()))
e = next(
    f["off"]
    for f in normal[0]["causes"]["functions"].values()
    if f["off"]["shown"] and f["off"]["se"] > 0
)
n = normal[0]["input"]["n"]
validate(e, n)
for label, changes in (
    ("p-value missing beside a positive SE", {"p_value": "NaN"}),
    ("limit missing", {"ci_lower": "NaN"}),
):
    a = dict(e, display=dict(e["display"], **changes))
    fail(label, partial(validate, a, n), (AssertionError, TypeError))
assert list(index_list("hazard", "dev"))[:3] == [0, 1, 2]
assert a_seed("dev", 100, 0.2, 0.5, 3) == [408993, 100, 2, 5, 3]
assert b_seed("dev", 1, 2) == [409000, 2]
for defect in ("method", "part", "index", "order"):
    rows = deepcopy(normal)
    if defect == "order":
        rows.reverse()
    else:
        rows[1][defect] = "unexpected"
    fail("schedule " + defect, partial(check, rows))
print("Development schedule verified")


def move_point(item):
    item["psi"] = item["display"]["psi"] = math.nextafter(item["psi"], math.inf)


def reject_beside_step(item, field, replacement):
    moved = deepcopy(item)
    move_point(moved)
    gaps("hazard", item, moved, Counter())
    assert moved["display"][field] != replacement
    moved["display"][field] = replacement
    fail("point step and " + field, lambda: gaps("hazard", item, moved, Counter()))


# The reading's hazard mutations preserve the within-fit copies.
_, hazard = read_triple("hazard")
check(hazard, method="hazard")
for diagnostic in (False, True):
    rows = deepcopy(hazard)
    if diagnostic:
        fit = rows[-1]["any"]
        f = fit["functions"]["T"]
        copies = [fit["estimates"]["risk_regimen[one @ t=3]"], f["off"], f["on"]]
    else:
        copies = list(rows[-1]["causes"]["functions"]["T"].values())
    for item in copies:
        move_point(item)
    check(rows, method="hazard")
    for item in copies:
        d = item["display"]
        if diagnostic:
            assert d["plugin_interval_lower"] == d["plugin_interval_upper"] == "NaN"
            d.update(plugin_interval_lower=0.9, plugin_interval_upper=1.0)
        elif item["shown"]:
            assert d["p_value"] == 0
            d["p_value"] = 0.75
    fail(
        "hazard diagnostic" if diagnostic else "hazard p 0 to .75",
        partial(check, rows, method="hazard"),
    )

_, rows = read_triple(method, 3)
check(rows, i=3)
copies = rows[-1]["causes"]["functions"]["T"]
for item in copies.values():
    move_point(item)
check(rows, i=3)
for key in ("off", "on"):
    copies[key]["display"]["p_value"] = 0.75
fail("non-full iterated p", lambda: check(rows, i=3))

_, rows = read_triple(method, 39)
zero = rows[0]["causes"]["functions"]["rmst"]["off"]
assert zero["se"] == 0 and zero["display"]["p_value"] == "NaN"
moved = deepcopy(zero)
move_point(moved)
moved["display"].update(ci_lower=moved["psi"], ci_upper=moved["psi"])
for item in (zero, moved):
    validate(item, rows[0]["input"]["n"])
gaps("hazard", zero, moved, Counter())
moved["display"]["p_value"] = 0.25
validate(moved, rows[0]["input"]["n"])
fail("hazard zero mark", lambda: gaps("hazard", zero, moved, Counter()))

public = hazard[0]["causes"]["functions"]["T"]["off"]
hidden = hazard[0]["any"]["functions"]["T"]["off"]
for item in (public, hidden):
    for key, value in item["display"].items():
        reject_beside_step(
            item, key, value + 1 if isinstance(value, float) else "changed"
        )
for key in ("plugin_interval_lower", "plugin_interval_upper"):
    reject_beside_step(normal[0]["causes"]["functions"]["T"]["point"], key, 42.0)

# Use the actual worker on the one-visit panel from the reading.
with patch.object(
    sys,
    "argv",
    ["worker.py", "dev", "iterated_mean", "0", "build", "unused", "development"],
):
    import worker as w


def check_step(scale, estimate):
    shifted = replace(estimate, psi=math.nextafter(estimate.psi, math.inf))
    assert shifted.interval_scale == estimate.interval_scale == scale
    a, b = w.snapshot(estimate), w.snapshot(shifted)
    assert a["psi"] != b["psi"] and a["se"] == b["se"] > 0
    for item in (a, b):
        validate(item, estimate.n)
    gaps("hazard", a, b, Counter())
    fields = (
        ("ci_lower", "ci_upper", "p_value")
        if a["shown"]
        else ("plugin_interval_lower", "plugin_interval_upper")
    )
    print(scale, "library step passed", *fields)
    for key in fields:
        original = a["display"][key]
        # Keep p-values in range even at a boundary.
        sign = -1 if key == "p_value" and original > 0.5 else 1
        changed = deepcopy(b)
        changed["display"][key] = original + sign * 0.9e-9
        gaps("hazard", a, changed, Counter())
        changed["display"][key] = b["display"][key] + sign * 1.1e-9
        fail(f"{scale} {key} 1.1e-9", partial(gaps, "hazard", a, changed, Counter()))
        fixed = deepcopy(a)
        fixed["display"][key] = math.nextafter(original, sign * math.inf)
        fail(
            f"{scale} {key} fixed inputs", partial(gaps, "hazard", a, fixed, Counter())
        )


# Orthogonal arm curves give a bounded difference eligible for MOVER.
one = np.tile([0.3, -0.1, -0.1, -0.1], 25)
zero_curve = np.tile([0.0, 0.2, -0.2, 0.0], 25)
make = partial(make_estimate, n=len(one), rule_widened=False)
level = partial(make, scale="level", bounds=(0.0, 1.0))
first = level("first", 0.53, one)
second = level("second", 0.5, zero_curve)
difference = make("difference", first.psi - second.psi, one - zero_curve)
for scale, estimate in (
    ("identity", difference),
    ("range_logit", first),
    ("skew_t", replace(difference, skew_interval=True)),
    ("mover", replace(difference, bounds=(-1.0, 1.0), components=(first, second))),
):
    assert estimate.supplies_inference
    check_step(scale, estimate)
    check_step(scale, replace(estimate, inference="constant_node_plugin"))

# A zero starting p-value makes the exact boundary and its neighbors testable.
assert public["display"]["p_value"] == 0
for field, shown in (("psi", "psi"), ("se", "std_err")):
    moved = deepcopy(public)
    moved[field] = moved["display"][shown] = math.nextafter(public[field], math.inf)
    for value in (math.nextafter(1e-9, 0.0), 1e-9):
        moved["display"]["p_value"] = value
        gaps("hazard", public, moved, Counter())
    print(field, "step below and at 1e-9 passed")
    moved["display"]["p_value"] = math.nextafter(1e-9, math.inf)
    fail(field + " step above 1e-9", partial(gaps, "hazard", public, moved, Counter()))


np.random.seed(88002)
W, A, i = np.indices((2, 2, 25)).reshape(3, -1)
P = (W == 0) & (i < 10)
Q = ~P & ((A == W) | (i == 13))
panel = pd.DataFrame(
    {
        "W": W,
        "A": A,
        "P1": P.astype(int),
        "Q1": Q.astype(int),
        "E1": (P | Q).astype(int),
        "wt": 1.0,
    }
)
paths = {
    key: {
        "seen": [["P", 1], ["Q", 1]],
        "full": full,
        "survivor": not full,
        "paid": False,
    }
    for key, full in (("rule", True), ("ctl", False))
}
meta = {
    "n": 100,
    "K": 1,
    "cs": "PQ",
    "static": False,
    "weighted": False,
    "label": "rule",
    "paths": paths,
}
fit = read(w.dump(w.fit(panel, meta, False)))
check_fit(fit, meta, False, True)
difference = fit["estimates"][name("rule vs ctl", "P", 1)]
assert (
    difference["display"]["effective_df"]
    == difference["dfs"]["effective_df"]
    == "infinite"
)
gaps(method, difference, deepcopy(difference), Counter())
print("infinite effective df passed")
reject_beside_step(difference, "effective_df", 50.0)
bad = deepcopy(difference)
bad["display"]["effective_df"] = 50.0
fail("inconsistent effective df", lambda: validate(bad, 100))
del bad["display"]["effective_df"]
fail("missing infinite effective df", lambda: validate(bad, 100), KeyError)
for key, value in (
    ("ci_upper", math.inf),
    ("p_value", -math.inf),
    ("std_err", math.nan),
    ("effective_df", -math.inf),
    ("effective_df", math.nan),
    ("reference_df", math.inf),
):
    fail("nonfinite " + key, partial(w.display, key, value))
