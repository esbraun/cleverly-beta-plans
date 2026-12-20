"""Synthetic checks for the post-fit preflight. Never call an estimator."""
from post_main import aggregate, classify, fingerprint, gate, validate_sheet
from post_main_plan import (BATCH, CAP, GIB, KEYS, LABEL, admission, allowance, at,
                            cap, dependencies, floor_bytes, lease, r1, require, select)


def reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise ValueError("negative control passed")


def checks():
    require(sum(map(len, BATCH.values())) == 478, "main count")
    require(len({LABEL(k) for k in KEYS.values()}) == 544, "unique names")
    for bad in ("A0:0-1", "R1:2-3", "A0:1-1,A0:1-2", "A0:2-2,A0:1-1",
                "R1:1-1,R1x:1-1", "P:1-1", "A1:1-1", "A1b:1-64"):
        reject(select, bad)
    require(len(select("A1a:1-18,A1b:1-63,A1c:1-15")) == 96, "A1 split")
    require(len(select("R1:1-2")) == 2, "R1")
    require(classify([], False, False) == "pending", "unstarted")
    require(classify(["start"], False, False) == "uncertain", "lost receipt")
    require(classify(["start"], True, False) == "candidate", "needs verification")
    reject(classify, ["start", "start"], True, False)
    reject(classify, ["hold"], True, False)
    reject(classify, [], True, False)
    reject(classify, ["start"], False, True)
    total = 32 * GIB
    require(not cap(CAP - 1, 29 * GIB - 1, total), "inside caps")
    require(cap(CAP, 29 * GIB, total) == ["time", "rss"], "both limits")
    require(cap(CAP, 1, total) == ["time"], "time")
    require(cap(1, 29 * GIB, total) == ["rss"], "rss")
    key = BATCH["R1"][1]
    require(key[:3] == ("refute", "cat", "L1"), "R1 order")
    require(floor_bytes(at(key, "K")) == 31061225472, "encoded gate")
    require(set(dependencies(at(key, "K"))) == {at(key, c) for c in "EJ"}, "joint path")
    inputs = [dict(slowest=f, peak=f * 100, setup=u) for f, u in [(2, 10), (5, 4), (1, 6)]]
    smoke = dict(fit=2, tool=240, preview=1, peak=100)
    r = r1(smoke, inputs)
    require(r["r"] == 2 and r["seconds"] == 2470 and r["peak"] == 1000, "price inputs")
    require(r1(dict(smoke, tool=1), inputs)["seconds"] == 1270, "replay floor")
    reject(r1, smoke, inputs[:2])
    data = {}
    for c in "PABCDE":
        k = at(key, c)
        data[k] = dict(size=list(k[3:]), elapsed=100., peak=100, setup=10., fit=60.,
                       prep=2., tool=28., work=30., digest="control")
    a, b, c, d, e, j = (at(key, x) for x in "ABCDEJ")
    data[key]["elapsed"] = 330.
    require(admission(b, data.get, total)["holds"] == ["time"], "B equality")
    require(not admission(a, data.get, total)["holds"], "A open")
    data[key]["elapsed"] = 1100.
    require(admission(a, data.get, total)["holds"] == ["time"], "A equality")
    states = {k: "measured" for k in data}
    states[b] = "hold"
    require(gate(e, states, data, total)[0] == "blocked", "p hold")
    require(gate(d, states, data, total)[0] == "ready", "n unaffected")
    states[b] = "pending"
    require(gate(e, states, data, total)[0] == "wait", "missing")
    states[b] = "ready"
    require(gate(e, states, data, total)[0] == "conditional", "conditional")
    data[e]["elapsed"] = 200.
    data[d]["peak"] = 1480
    project = admission(j, data.get, total)
    require(project["seconds"] == 200 and project["peak"] == 3480, "opposite J gates")
    data[a]["elapsed"] = 30.
    require(abs(admission(j, data.get, total)["seconds"] - 600) < 1e-6, "J power")
    data[a]["elapsed"] = 600.
    require(admission(j, data.get, total)["seconds"] == 200, "nonnegative slope")
    require(allowance(j, data.get, lambda *_: None, project)["seconds"] > 0, "J allowance")
    balance = ("balance", "num", "L0", 100000, 20)
    unknown = allowance(balance, {at(balance, "P"): data[key]}.get, lambda *_: None, None)
    require(unknown["seconds"] == CAP and "unresolved" in unknown["route"], "branch price")
    require(lease([], 8)["hours"] == 0 and lease([3299, 3299], 8)["hours"] == 3, "packing")
    require(lease([3299] * 13, 8)["split"], "lease limit")
    reject(lease, [10], 7)
    sheet = dict(budget=lease([20], 8), cells=[dict(state="ready")])
    validate_sheet(sheet, fingerprint(sheet), 2)
    reject(validate_sheet, sheet, fingerprint(sheet), 1)
    reject(validate_sheet, sheet, "changed", 2)
    waiting = dict(sheet, cells=[dict(state="wait")])
    reject(validate_sheet, waiting, fingerprint(waiting), 2)
    row = dict(actual=0, calls=0, learner=0., fits=[], largest=[0, 0], design_bytes=11840000,
               delta=0, design_equiv=0., stage="support")
    require(not aggregate(row, key), "no access")
    require(aggregate(dict(row, calls=2, learner=.1), key), "prediction-only stage")
    reject(aggregate, dict(row, calls=2), key)
    reject(aggregate, dict(row, actual=1), key)
    reject(aggregate, dict(row, design_bytes=8000000), key)
