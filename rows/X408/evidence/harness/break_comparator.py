"""Negative controls on an existing *development* rehearsal. No final inputs."""

import sys
from copy import deepcopy

from comparator import (
    Counter,
    InfrastructureError,
    Path,
    compare_rows,
    gaps,
    preflight,
    read,
    validate,
)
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


def read_triple(method):
    prefixes = [folder / f"{method}-0-{run}" for run in RUNS]
    manifests = [read(p.with_suffix(".json").read_text()) for p in prefixes]
    rows = []
    for p in prefixes:
        with p.with_suffix(".jsonl").open() as f:
            rows.append(read(f.readline()))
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
    fail(label, lambda: preflight(m), InfrastructureError)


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
    fail(defect, lambda: check(rows), (AssertionError, KeyError, ValueError))
e = normal[0]["causes"]["functions"]["T"]["off"]
for label, engine, se, gap in (
    ("hazard point", "hazard", 1.0, 1.1e-9),
    ("zero SE", "iterated_mean", 0.0, 1e-15),
    ("relative", "iterated_mean", 1e-5, 1e-13),
):
    a = dict(e, se=se)
    fail(label, lambda: gaps(engine, a, dict(a, psi=a["psi"] + gap), Counter()))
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
    fail(label, lambda: validate(a, n), (AssertionError, TypeError))
assert list(index_list("hazard", "dev"))[:3] == [0, 1, 2]
assert a_seed("dev", 100, 0.2, 0.5, 3) == [408993, 100, 2, 5, 3]
assert b_seed("dev", 1, 2) == [409000, 2]
for defect in ("method", "part", "index", "order"):
    rows = deepcopy(normal)
    if defect == "order":
        rows.reverse()
    else:
        rows[1][defect] = "unexpected"
    fail("schedule " + defect, lambda: check(rows))
print("Development schedule verified")
