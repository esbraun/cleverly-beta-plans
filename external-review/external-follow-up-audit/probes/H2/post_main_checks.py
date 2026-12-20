"""Synthetic checks for the post-fit preflight. Never call an estimator."""
from contextlib import chdir, redirect_stdout
from io import StringIO
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import post_main as m
from post_main import aggregate, classify, fingerprint, gate, validate_sheet
from post_main_plan import (BATCH, CAP, GIB, KEYS, LABEL, admission, allowance, at,
                            cap, dependencies, floor_bytes, lease, r1, require, select)


def reject(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except ValueError:
        return
    raise ValueError("negative control passed")


def synthetic_pair(key):
    """Write a complete artificial four-repeat record in temporary storage."""
    env = m.p.environment(m.p.configure(*key), 4)
    env.update(total=32 * GIB, available=31 * GIB)
    ref = Path("runs/H-ladder-pilot/point-L0-10000-100.jsonl")
    if not ref.exists():
        ref.parent.mkdir(parents=True)
        m.write(ref, env)
    base = dict(status="completed", returned="synthetic", calls=0, refits=0, failed=0, fits_by_refit=[],
                actual=0, fits=[], largest=[0, 0], wall=.25, learner=0., overhead=.25,
                base=100, peak=100, samples=3, warnings={}, delta=0, design_equiv=0.,
                design_bytes=8 * key[3] * key[4])
    rows = [dict(base, stage="plan", i=0, min=4, max=4, exact=True)]
    for i in range(4):
        rows.append(dict(base, stage="fit", i=i, estimates=1, first=1., generated=[],
                         width=100, calls=4, actual=4, fits=[["G", 20, 5, 4]],
                         learner=.125, overhead=.125))
        if key[0] == "plot_confounding":
            rows.append(dict(base, stage="evalue", i=i, returned="EValue"))
            rows.append(dict(base, stage=key[0], i=i, returned="Figure", axes=1, drawn=1))
        else:
            rows.append(dict(base, stage=key[0], i=i, rows=100))
    end = m.p.summary(env, rows, 100, 10.)
    file = m.pilot.path(key)
    file.parent.mkdir(exist_ok=True)
    with file.open("x") as f:
        for row in [env, *rows, end]:
            print(m.dump(row), file=f)
    Path(str(file) + ".status").write_text("0\n")
    return m.verified(key)


def pricing_controls():
    # The target must be flagged before a first measurement, even with an
    # apparently stable source. Exercise all groups, including both kinds.
    flagged = set(("assess diagnostics sensitivity refute balance nuisance_models "
                   "plot_balance plot_calibration tipping_gamma robustness_value omitted "
                   "truncation_curve missingness benchmark simulate plot_sensitivity "
                   "plot_confounding").split())
    for key in KEYS.values():
        require((m.plan.route(key) != "pilot_fixture") == (key[0] in flagged),
                ("prospective route", key))
    fixed = ("support", "num", "L0", 10000, 100)
    plot = ("plot_confounding", *fixed[1:])
    with TemporaryDirectory() as scratch, chdir(scratch):
        stable, curve = synthetic_pair(fixed), synthetic_pair(plot)
        # A reader-only alert on a nominally fixed route.
        file = m.pilot.path(fixed)
        env, *rows, _ = map(m.json.loads, file.read_text().splitlines())
        for row in rows[2::2]:
            row.update(calls=1, learner=.125, overhead=.125)
        file.write_text("".join(m.dump(x) + "\n" for x in
                                [env, *rows, m.p.summary(env, rows, 100, 10.)]))
        alert = m.verified(fixed)
    require(alert["pricing"]["review_price"] and not stable["pricing"]["review_price"],
            "reader alert missing")
    total = 32 * GIB
    states = {k: "pending" for k in KEYS.values()}
    data = {}
    for k in [*m.pilot.SMOKE, *m.pilot.PILOT]:
        states[k], data[k] = "measured", stable

    def propose(*keys, ram=total):
        slices = [f"{group}:{i}-{i}" for group, i in map(m.POSITIONS.get, keys)]
        with patch.object(m, "proxy", return_value=None):
            return m.proposal(",".join(slices), 10., ram, (states, data, {}))

    for op in flagged:
        key = (op, *fixed[1:])
        both = propose(at(key, "A"), at(key, "C"))
        first, second = both["cells"]
        require(first["state"] == "ready" and first["reservation"]["seconds"] == CAP
                and second["state"] == "review_after_receipt"
                and "reservation" not in second, ("unpriced transition", op))
        reject(validate_sheet, both, fingerprint(both), 12)

    # The optional second 400-vertex E-value curve is a bounded adjustment.
    data[plot] = curve
    narrow = propose(at(plot, "B"))
    path, = narrow["cells"][0]["reservation"]["paths"]
    require(path["basis"] == "two_curve_allowance" and path["original_work"] == 20
            and path["projected_work"] == 30 and path["projected_fit"] == 10
            and path["seconds"] == 71, "EValue no-discount price")
    digest = fingerprint(narrow)
    path["max_curves"] = 1
    reject(validate_sheet, narrow, digest, 2)
    for mutation in (dict(preparation=None), dict(curve_only=False), dict(review_price=True)):
        data[plot] = dict(curve, pricing=dict(curve["pricing"], **mutation))
        require(propose(at(plot, "A"))["cells"][0]["reservation"]["seconds"] == CAP,
                "unverified plot allowance")
    data[plot] = curve
    states[at(plot, "A")] = "measured"
    data[at(plot, "A")] = dict(curve, size=[30000, 100], work=20., prep=10., tool=10.)
    cost = propose(at(plot, "C"))["cells"][0]["reservation"]["paths"][0]
    require(cost["projected_work"] == cost["original_work"] > cost["fallback_work"],
            "larger original price")

    # Fixed paths can still pack. Recheck the actual conditional predecessor
    # before a start. Changed work, even when individually resolved, must stop.
    a, b, c = (at(fixed, x) for x in "ABC")
    sheet = propose(a, c)
    require(sheet["cells"][1]["state"] == "conditional" and
            sheet["cells"][0]["reservation"]["seconds"] == 20, "fixed route")
    record = dict(total=total, action="start", route="pilot_fixture",
                  inputs={LABEL(fixed): stable, LABEL(a): stable})
    m.bind(c, sheet, record)
    changed = dict(stable, pricing=dict(stable["pricing"], fit_counts=[8, 24, 1]))
    for new in (alert, changed):
        record["inputs"][LABEL(a)] = new
        reject(m.bind, c, sheet, record)
    data[fixed] = alert
    first, second = propose(a, c)["cells"]
    require(first["reservation"]["seconds"] == CAP and second["state"] == "review_after_receipt",
            "unexpected reader flag ignored")
    states[a], data[a] = "measured", dict(stable, size=[30000, 100])
    require(propose(c)["cells"][0]["reservation"]["seconds"] == CAP, "non-anchor flag")
    data[fixed] = changed
    require(propose(c)["cells"][0]["reservation"]["seconds"] == CAP, "changed fit count")
    data[fixed] = stable
    require(propose(c)["cells"][0]["reservation"]["seconds"] == 14, "local price")

    # The floor is prospective. Actual RAM still governs each decision.
    floor = 31 * GIB
    require(fingerprint(propose(b, ram=floor)) == fingerprint(propose(b, ram=total-8192)),
            "per-boot RAM changed price")
    reject(propose, b, ram=floor-1)
    reject(m.check_ram, floor-1, total)
    reject(m.check_ram, floor, 33*GIB+1)
    data[fixed] = dict(stable, peak=(28 * GIB + 9) // 10)
    mixed = propose(b, c)
    require(mixed["total"] == floor and mixed["cells"][0]["state"] == "hold"
            and mixed["cells"][1]["state"] == "ready"
            and gate(b, states, data, total)[0] == "ready", "prospective RSS boundary")
    with TemporaryDirectory() as tmp:
        reject(m.order, Path(tmp), mixed, fingerprint(mixed), 2, total)
        require(not (Path(tmp) / "reviewed.json").exists(), "changed hold ordered")

    # Each kind keeps its dedicated price even though replay work is flagged.
    for deferred in BATCH["R1"]:
        smoke = dependencies(deferred)[0]
        data[smoke] = dict(stable, fit=2., tool=240., preview=1., peak=100)
        for match in dependencies(deferred)[1:]:
            data[match] = dict(stable, slowest=5., setup=10.)
        only, = propose(deferred)["cells"]
        require(only["reservation"] == dict(basis="R1", seconds=2470.)
                and len(only["price_review"]["inputs"]) == 4, "R1 override")


def receipts():
    # No live inventory or learner access. Only the prerequisite digest is
    # changed in the mutation. The altered pilot still verifies in isolation.
    key = ("balance", "num", "L0", 30000, 100)
    parent = at(key, "P")
    label = LABEL(key)
    with TemporaryDirectory() as scratch:
        with chdir(scratch):
            parent_data = synthetic_pair(parent)
        states = {k: "pending" for k in KEYS.values()}
        data = {}
        for k in [*m.pilot.SMOKE, *m.pilot.PILOT]:
            states[k], data[k] = "measured", parent_data
        snapshot = states, data, {}

        def proposal_for(*keys):
            slices = []
            for k in keys:
                name, i = m.POSITIONS[k]
                slices.append(f"{name}:{i}-{i}")
            return m.proposal(",".join(slices), 10., 32 * GIB, snapshot)

        sheet = proposal_for(key)
        price = fingerprint(sheet)
        with chdir(scratch), patch.dict(os.environ, MAIN_PRICE=price, MAIN_REV="a" * 40):
            def approved(tag):
                folder = m.ROOT / tag
                for name in ("decisions", "logs", "inflight", "nostart"):
                    (folder / name).mkdir(parents=True)
                with (folder / "order").open("x") as out, redirect_stdout(out):
                    m.order(folder, sheet, price, 2, 32 * GIB)
                return folder

            def invoke(action, folder):
                buf = StringIO()
                with redirect_stdout(buf):
                    m.execute(action, folder, key, 32 * GIB)
                return buf.getvalue()

            def invalid():
                require(m.inventory()[0][key] == "invalid", "orphan incorrectly accepted")

            first = approved("control-a")
            path = first / "decisions" / (label + ".json")
            marker = first / "nostart" / path.name
            done = first / "logs" / (label + ".verified")
            started = done.with_suffix(".started")
            snap = first / "inflight" / (label + "-1650.jsonl")
            for stray in (marker, started, done, snap):
                m.write(stray, {})
                invalid()
                stray.unlink()
            upstream = m.pilot.path(parent)
            original = upstream.read_bytes()
            upstream.write_bytes(b" " + original)
            require(m.verified(parent)["digest"] != parent_data["digest"], "no mutation")
            reject(invoke, "decide", first)
            require(not path.exists(), "changed pilot admitted")
            upstream.write_bytes(original)
            require(invoke("decide", first).strip() == "start", "gate")
            require(m.prior(key)[0] == "uncertain", "interrupted gate")
            invoke("nostart", first)
            m.write(done, {})
            invalid()
            done.unlink()
            valid_marker = marker.read_bytes()
            marker.write_text("{}")
            invalid()
            marker.write_bytes(valid_marker)
            require(m.prior(key)[0] == "pending", "valid no-start")
            second = approved("control-b")
            invoke("decide", second)
            gate_file = second / "decisions" / path.name
            decision = m.load(gate_file)
            reject(m.bind, key, sheet, dict(decision, total=31 * GIB - 1))
            reject(m.execute, "nostart", second, key, 32 * GIB - 8192)
            m.open_start(second, key, 32 * GIB, decision)
            start = second / "logs" / started.name
            correct = start.read_bytes()
            synthetic_pair(key)
            start.unlink()
            reject(invoke, "verify", second)
            invalid()
            m.write(start, {"decision": "wrong"})
            reject(invoke, "verify", second)
            invalid()
            start.write_bytes(correct)
            with patch.object(m, "verified", return_value=dict(parent_data, host_total=32*GIB-8192)):
                reject(invoke, "verify", second)
            result = invoke("verify", second)
            (second / "logs" / done.name).write_text(result)
            require(m.inventory()[0][key] == "measured", "complete chain")
            altered = dict(decision, total=32*GIB-8192)
            gate_file.write_text(m.dump(altered) + "\n")
            start.write_text(m.dump(dict(decision=m.sha(gate_file.read_bytes()))) + "\n")
            invalid()
            gate_file.unlink()
            invalid()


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
                       prep=2., tool=28., work=30., digest="control",
                       pricing=dict(operation=dict(regime=None), preparation=None,
                                    fit_counts=[4, 12, 1], prediction_only=[],
                                    review_price=False, unpriced_reasons=["unknown"]))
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
    pricing_controls()
    receipts()
