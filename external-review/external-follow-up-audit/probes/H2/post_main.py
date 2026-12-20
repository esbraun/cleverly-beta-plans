"""GCP-only post-fit preflight, immutable decisions and one-key execution."""
import hashlib
import json
import math
import os
from pathlib import Path
import re
import signal
import sys

import post_main_plan as plan
import post_routes_work as work_reader
from post_main_plan import (CAP, GIB, KEYS, LABEL, POSITIONS, dependencies,
                            floor_bytes, group, p, pilot, require)
import axis
import axis_release

ROOT = Path("runs/H-post-main")
PIN = p.h.PIN


def dump(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, value):
    with path.open("x") as f:
        print(dump(value), file=f, flush=True)
        os.fsync(f.fileno())


def load(path):
    return json.loads(path.read_text())


def hardware():
    require(sys.platform == "linux" and __debug__, "Linux, no -O")
    require(Path("/sys/class/dmi/id/product_name").read_text().strip() == "Google Compute Engine",
            "GCE required")
    require(all(os.environ.get(k) == v for k, v in dict(p.h.THREADS, PYTHONHASHSEED="0",
                                                        MPLBACKEND="Agg").items()), "thread/env drift")
    env = p.environment(p.configure("assess", "num", "L0", 10000, 100), 4)
    require(p.check_env(env) and os.cpu_count() == 8, "environment")
    mount = Path("/sys/fs/cgroup")
    entries = Path("/proc/self/cgroup").read_text().splitlines()
    require(len(entries) == 1 and entries[0].startswith("0::/"), "unified cgroup required")
    node = (mount / entries[0][4:]).resolve(strict=True)
    require(node.is_relative_to(mount) and (mount / "cgroup.controllers").exists(), "cgroup path")
    limits = []
    while node != mount:
        details = {}
        for name in ("cpu.max", "memory.max", "memory.high"):
            file = node / name
            # An inactive controller delegates its constraints to ancestors.
            if not file.exists():
                continue
            raw = file.read_text().strip()
            details[name] = raw
            value = raw.split()[0]
            if value != "max":
                floor = 8 * int(raw.split()[1]) if name == "cpu.max" else env["total"]
                require(int(value) >= floor, ("quota", name, raw))
        limits.append(details)
        node = node.parent
    return dict(machine=env, quotas=limits, controllers=(mount / "cgroup.controllers").read_text().split())


def aggregate(row, key):
    require(row["actual"] == sum(item[3] for item in row["fits"]) <= row["calls"], "model fits")
    require(all(item[3] > 0 for item in row["fits"]), "multiplicity")
    require((row["calls"] > 0) == (row["learner"] > 0), "wrapper clock")
    unit = 8 * max(key[3] * plan.width(key), math.prod(row["largest"]))
    require(row["design_bytes"] == unit and row["design_equiv"] == row["delta"] / unit,
            "design denominator")
    return row["stage"] != "fit" and row["actual"] == 0 and row["calls"] > 0


def verified(key):
    smoke = key in pilot.SMOKE
    final = pilot.verify(key, 1 if smoke else 4)
    file = pilot.path(key)
    raw = file.read_bytes()
    env, *rows, end = [json.loads(line) for line in raw.splitlines()]
    require(end == final and env["available"] >= floor_bytes(key), file)
    data = dict(digest=sha(raw), elapsed=end["elapsed"], peak=end["peak"], size=list(key[3:]))
    require(0 < data["elapsed"] < CAP and 0 < data["peak"] < env["total"] - 3 * GIB, file)
    if key[1] == "raw":
        return data
    prediction_only = []
    for row in rows:
        if aggregate(row, key):
            prediction_only.append([row["stage"], row["i"]])
    fits = [r["wall"] for r in rows if r["stage"] == "fit"]
    inspected = work_reader.inspect(key, env, rows, end)
    pricing = {field: inspected[field] for field in (
        "operation", "preparation", "unpriced_reasons", "review_price")}
    counts = [[r["actual"], r["calls"], r["estimates"]] for r in rows if r["stage"] == "fit"]
    pricing.update(fit_counts=counts[0] if all(c == counts[0] for c in counts) else None,
                   prediction_only=prediction_only)
    if key[0] == "plot_confounding":
        pricing["curve_only"] = (
            pricing["unpriced_reasons"] == [work_reader.UNKNOWN[key[0]]]
            and all(r["axes"] == r["drawn"] == 1 for r in rows if r["stage"] == key[0])
        )
    tool = sum(r["wall"] for r in rows if r["stage"] == key[0])
    prep = sum(r["wall"] for r in rows if r["stage"] == p.PREP.get(key[0]))
    data.update(fit=sum(fits), slowest=max(fits), prep=prep, tool=tool, work=prep + tool,
                preview=prep if key[0] == "refute" else 0.,
                setup=data["elapsed"] - sum(fits) - prep - tool,
                prediction_only=prediction_only, pricing=pricing, host_total=env["total"],
                warnings=sorted({w for r in rows for w in r["warnings"]}))
    require(data["setup"] >= rows[0]["wall"], "negative setup")
    return data


def proxy(anchor, key):
    if key[1] != "num" or key[0] in plan.SPECIAL:
        return None
    family = "surv" if key[0] in ("plot_curve", "plot_weights") else "point"

    def elapsed(k):
        cell = family, k[2], (k[3] // 1000, k[4])
        file = axis.path(*cell)
        status = Path(str(file) + ".status")
        if not (file.exists() or status.exists()) or axis.read(*cell) is None:
            return None
        axis_release.verify(cell)
        return sum(r["wall"] for r in axis_release.lines(file)[2:6])

    start, finish = elapsed(anchor), elapsed(key)
    return finish / start if start and finish else None


def classify(actions, exists, original):
    """Only signed-off no-start decisions may have been removed from actions."""
    require(len(actions) <= 1, "duplicate decision")
    if original:
        require(not actions, "main decision for a pilot")
    if not actions:
        require(original or not exists, "main receipt without decision")
        return "candidate" if exists else "pending"
    if actions == ["start"]:
        return "candidate" if exists else "uncertain"
    require(not exists and actions[0] in ("hold", "blocked"), "contradictory hold")
    return actions[0]


def evidence(full=False):
    """Index durable evidence in either direction, including orphan packets."""
    index = {}
    for folder in ROOT.iterdir():
        if not folder.is_dir():
            continue
        for area, pattern in (
            ("decisions", r"(.+)\.json"), ("nostart", r"(.+)\.json"),
            ("logs", r"(.+)\.(started|verified|out|stderr|verify-error|gate)"
             if full else r"(.+)\.(started|verified)"),
            ("inflight", r"(.+)-[0-9]+\.jsonl"),
        ):
            for path in (folder / area).glob("*"):
                match = re.fullmatch(pattern, path.name)
                if area == "logs" and (not match or (match[1] not in KEYS
                                        and match[2] == "stderr" and match[1] in
                                        {"check", "inventory", "price", "order"})):
                    continue
                require(match and match[1] in KEYS and path.is_file(), ("unknown receipt", path))
                name = match[1]
                kind = match[2] if area == "logs" else area
                items = index.setdefault(name, {}).setdefault(folder, {})
                items.setdefault(kind, []).append(path)
    return index


def authorized(folder, label, price):
    sheet = load(folder / "reviewed.json")
    require(fingerprint(sheet) == price and sheet["pin"] == PIN, "order fingerprint")
    labels = [c["label"] for c in sheet["cells"]]
    require(label in labels and labels == (folder / "order").read_text().splitlines()
            and len(set(labels)) == len(labels), "outside order")
    return sheet


def validate_start(folder, path):
    marker = folder / "logs" / (path.stem + ".started")
    require(marker.is_file() and load(marker) == dict(decision=sha(path.read_bytes())),
            ("start receipt", path.stem))


def prior(key, index=None):
    """Check attempted namespace even if the measurement packet is absent."""
    label = LABEL(key)
    file = pilot.path(key)
    exists = file.exists() or Path(str(file) + ".status").exists()
    previous, receipts = [], []
    if index is None:
        index = evidence()
    for folder, items in index.get(label, {}).items():
        require("decisions" in items, ("orphaned evidence", folder, label))
        require(all(path.stat().st_size == 0 for kind in ("gate", "stderr", "verify-error")
                    for path in items.get(kind, [])), "nonempty attempt error log")
        path, = items["decisions"]
        rec = load(path)
        require(rec["label"] == label and rec["pin"] == PIN and rec["attempt"] == folder.name
                and re.fullmatch("[0-9a-f]{40}", rec["rev"]), "wrong decision")
        sheet = authorized(folder, label, rec["price"])
        bind(key, sheet, rec)
        if "nostart" in items:
            marker = load(items["nostart"][0])
            require(marker["label"] == label and marker["decision"] == sha(path.read_bytes())
                    and rec["action"] == "start", "unmatched no-start")
            require(set(items) <= {"decisions", "nostart", "gate"}, "contradictory no-start")
            continue
        if rec["action"] != "start":
            require(set(items) <= {"decisions", "gate"}, "evidence after hold")
        if "started" in items:
            validate_start(folder, path)
        if "verified" in items:
            require(exists and "started" in items, "verification without start or pair")
        for snap in items.get("inflight", []):
            raw = snap.read_bytes()
            require(raw and file.is_file() and file.read_bytes().startswith(raw),
                    ("orphan or changed inflight", snap))
        previous.append(rec["action"])
        receipts.append(path.parent.parent / "logs" / (label + ".verified"))
    state = classify(previous, exists, key in pilot.SMOKE or key in pilot.PILOT)
    if state == "candidate":
        data = verified(key)
        if receipts:
            started = receipts[0].with_suffix(".started")
            gate_file = started.parent.parent / "decisions" / (label + ".json")
            require(load(started)["decision"] == sha(gate_file.read_bytes()),
                    ("start receipt", label))
            require(data["host_total"] == load(gate_file)["total"], "changed measurement RAM")
            require(dump(load(receipts[0])) == dump(data), ("verification receipt", label))
        return "measured", data
    return state, None


def gate(key, states, data, total):
    deps = dependencies(key)
    flags = [states[k] for k in deps]
    if any(flag in ("hold", "blocked") for flag in flags):
        return "blocked", None
    if any(flag not in ("measured", "conditional", "ready") for flag in flags):
        return "wait", None
    if any(flag != "measured" for flag in flags):
        return "conditional", None
    result = plan.admission(key, data.get, total)
    return ("hold" if result["holds"] else "ready"), result


def inventory():
    states, records, problems = {}, {}, {}
    index = evidence(full=True)
    for k in [*pilot.SMOKE, *KEYS.values()]:
        try:
            state, info = prior(k, index)
            if info is not None:
                records[k] = info
        except Exception as exc:
            state = "invalid"
            problems[LABEL(k)] = type(exc).__name__ + " " + str(exc)[:180]
        states[k] = state
    return states, records, problems


def check_ram(bound, total):
    require(bound == plan.PRICE_RAM <= total <= 33 * GIB, "outside reviewed RAM range")


def proposal(spec, checkpoint, total, snapshot):
    check_ram(plan.PRICE_RAM, total)
    keys = plan.select(spec)
    states, data, errors = snapshot
    states = states.copy()
    require(not errors and "uncertain" not in states.values(), ("reconcile first", errors))
    base = [*pilot.SMOKE, *pilot.PILOT]
    require(all(states[k] == "measured" for k in base), "smoke/pilot pending")
    items, times, affected = [], [], set()
    for k in keys:
        require(states[k] == "pending", ("already recorded", LABEL(k)))
        state, decision = gate(k, states, data, plan.PRICE_RAM)
        review = plan.price_review(k, data.get)
        if review["policy"] != "standard":
            affected.add(k)
        if state == "conditional" and (k in affected or affected.intersection(dependencies(k))):
            state = "review_after_receipt"
        states[k] = state
        row = dict(label=LABEL(k), position=POSITIONS[k], state=state, projection=decision,
                   floor=floor_bytes(k), route=plan.route(k), price_review=review,
                   dependencies={LABEL(d): data.get(d, {}).get("digest", states[d])
                                 for d in dependencies(k)})
        if state in ("ready", "conditional"):
            cost = plan.allowance(k, data.get, proxy, decision, review)
            row["reservation"] = cost
            times.append(cost["seconds"])
        items.append(row)
    budget = plan.lease(times, checkpoint, len(items) - len(times))
    # Include the driver and all frozen pilot inputs in the reviewed fingerprint.
    files = [Path(__file__), Path(plan.__file__), Path(p.__file__), Path(pilot.__file__),
             Path(work_reader.__file__),
             Path(p.h.__file__), Path(axis.__file__), Path(axis_release.__file__),
             Path(__file__).with_name("post_main_checks.py"),
             Path("briefs/H-post-main.sh"), Path("briefs/short.sh")]
    return dict(schema=2, pin=PIN, spec=spec, checkpoint=checkpoint, total=plan.PRICE_RAM,
                scripts={f.name: sha(f.read_bytes()) for f in files},
                prerequisites={LABEL(k): data[k]["digest"] for k in base},
                cells=items, budget=budget)


def fingerprint(sheet):
    return sha(dump(sheet).encode())


def validate_sheet(sheet, approval, hours):
    require(fingerprint(sheet) == approval, "changed price sheet")
    require(1 <= sheet["budget"]["hours"] <= hours <= 12, "empty or underfunded")
    require(all(i["state"] in ("ready", "conditional", "hold", "blocked")
                for i in sheet["cells"]), "external predecessor or transition review")


def order(folder, sheet, approval, hours, total):
    validate_sheet(sheet, approval, hours)
    check_ram(sheet["total"], total)
    for item in sheet["cells"]:
        projection = item["projection"]
        if projection is not None:
            require(plan.cap(projection["seconds"], projection["peak"], total)
                    == projection["holds"], "review RAM-dependent change before ordering")
    write(folder / "reviewed.json", sheet)
    for item in sheet["cells"]:
        print(item["label"])


def bind(key, sheet, rec):
    check_ram(sheet["total"], rec["total"])
    item, = [r for r in sheet["cells"] if r["label"] == LABEL(key)]
    require(item["route"] == rec["route"] == plan.route(key), "changed scheduling route")
    require(set(item["dependencies"]) == set(rec["inputs"]), "changed input list")
    for name, expected in item["dependencies"].items():
        value = rec["inputs"][name]
        if expected in ("conditional", "ready"):
            require(item["state"] in ("conditional", "blocked") and
                    any(r["label"] == name for r in sheet["cells"]), "conditional dependency")
        else:
            require(expected == (value["digest"] if isinstance(value, dict) else value),
                    ("changed prerequisite", name))
    if rec["action"] == "start":
        review = plan.price_review(key, lambda k: rec["inputs"].get(LABEL(k)))
        quoted = item["price_review"]
        if item["state"] == "conditional":
            require(review["policy"] == quoted["policy"] == "standard"
                    and next(iter(review["inputs"].values())) == next(iter(quoted["inputs"].values())),
                    "new receipt requires price review")
        else:
            require(item["state"] == "ready" and quoted == review, "changed pricing evidence")
    if item["state"] == "ready":
        require(rec["action"] == "start" and rec["projection"] == item["projection"],
                "admission changed")
    elif item["state"] in ("blocked", "hold"):
        require(rec["action"] == item["state"] and rec["projection"] == item["projection"],
                "held key changed")


def decision(key, folder, total, committed=False):
    expected = "uncertain" if committed else "pending"
    require(prior(key)[0] == expected, "already attempted or missing admission")
    states, data = {}, {}
    for d in dependencies(key):
        states[d], data[d] = prior(d)
    state, result = gate(key, states, data, total)
    require(state in ("ready", "hold", "blocked"), "unverified predecessor")
    return dict(pin=PIN, rev=os.environ["MAIN_REV"], price=os.environ["MAIN_PRICE"],
                attempt=folder.name,
                label=LABEL(key), action="start" if state == "ready" else state,
                inputs={LABEL(k): data[k] or states[k] for k in states}, projection=result,
                total=total, required_available=floor_bytes(key), route=plan.route(key))


def open_start(folder, key, total, rec):
    label = LABEL(key)
    path = folder / "decisions" / (label + ".json")
    require(not (folder / "nostart" / path.name).exists(), "lease closed")
    require(dump(rec) == dump(decision(key, folder, total, committed=True)),
            "predecessor or gate changed since admission")
    write(folder / "logs" / (label + ".started"), dict(decision=sha(path.read_bytes())))


def execute(action, folder, key, total):
    label = LABEL(key)
    path = folder / "decisions" / (label + ".json")
    sheet = authorized(folder, label, os.environ["MAIN_PRICE"])
    check_ram(sheet["total"], total)
    if action == "decide":
        rec = decision(key, folder, total)
        bind(key, sheet, rec)
        write(path, rec)
        print(rec["action"])
        return
    rec = load(path)
    require(rec["total"] == total, "changed RAM since decision")
    require(rec["attempt"] == folder.name and rec["label"] == label
            and rec["action"] == "start" and rec["pin"] == PIN
            and rec["rev"] == os.environ["MAIN_REV"] and rec["price"] == os.environ["MAIN_PRICE"],
            "launch decision")
    bind(key, sheet, rec)
    if action == "nostart":
        require(prior(key)[0] == "uncertain" and
                not (folder / "logs" / (label + ".started")).exists(), "already started")
        write(folder / "nostart" / path.name, dict(label=label, decision=sha(path.read_bytes())))
    elif action == "work":
        open_start(folder, key, total, rec)
        signal.signal(signal.SIGTERM, p.h.interrupted)
        sys.exit(pilot.try_cell(key, 4))
    elif action == "verify":
        validate_start(folder, path)
        require(not (folder / "nostart" / path.name).exists(), "contradictory no-start")
        data = verified(key)
        require(data["host_total"] == total, "changed measurement RAM")
        print(dump(data))
    else:
        raise ValueError(action)


def main(args):
    hw = hardware()
    total = hw["machine"]["total"]
    action, folder, *rest = args
    folder = Path(folder)
    require(folder.parent == ROOT and folder.is_dir(), "run folder")
    pilot.synthetic()
    if action == "check":
        from post_main_checks import checks
        checks()
        print(dump(hw))
        for k in KEYS.values():
            print(dump(dict(label=LABEL(k), position=POSITIONS.get(k), group=group(k),
                            coordinate=plan.coord(k), deps=list(map(LABEL, dependencies(k))))))
        print(dump(dict(done=True, counts=plan.GROUPS, controls="passed")))
    elif action == "inventory":
        states, data, errors = inventory()
        for k, status in states.items():
            print(dump(dict(label=LABEL(k), state=status, record=data.get(k),
                            problem=errors.get(LABEL(k)))))
        print(dump(dict(done=True, records=len(data), invalid=len(errors))))
        require(not errors and "uncertain" not in states.values(), "inspect inventory")
    elif action in ("price", "order"):
        spec, t, *release = rest
        snapshot = inventory()
        if action == "price":
            pieces = spec.split("+")
            require(len(pieces) <= 64 and len(set(pieces)) == len(pieces), "price list")
            for piece in pieces:
                sheet = proposal(piece, float(t), total, snapshot)
                print(dump(dict(sha256=fingerprint(sheet), sheet=sheet)))
        else:
            sheet = proposal(spec, float(t), total, snapshot)
            approval, hours = release
            order(folder, sheet, approval, int(hours), total)
    else:
        label, = rest
        execute(action, folder, KEYS[label], total)


if __name__ == "__main__":
    main(sys.argv[1:])
