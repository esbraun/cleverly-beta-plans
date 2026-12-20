"""Read-only H2 GCE reader. Use only after reconciliation. No measurement entry point."""
from collections import Counter
import json
import math
import re
from pathlib import Path
from statistics import mean
import sys

import post_main as main
import post_main_plan as plan
from post_main_plan import KEYS, LABEL, at, dependencies, pilot, require
from post_routes_work import inspect, balance_case, CALL

EXTRA = Path("runs/H-post-dispositions.jsonl")
FAILURES = {"timed_out": "timeout", "guarded": "library_guard", "refused": "refusal",
            "crashed": "crash", "harness_guard": "external_stop"}
BASE = [*pilot.SMOKE, *pilot.PILOT]


def exceptions(rows):
    extra = {}
    for row in rows:
        name = row["label"]
        require(name in KEYS and name not in extra and row["reason"].strip()
                and row["review"].strip(), "unknown, duplicate or unsupported disposition")
        extra[name] = row
    return extra


def project(key, packet, states, records):
    deps = dependencies(key)
    state, projection = main.gate(key, states, records, packet["total"])
    expected = "start" if state == "ready" else state
    require(expected in {"start", "hold", "blocked"} and packet["action"] == expected
            and packet["inputs"] == {LABEL(k): records.get(k) or states[k] for k in deps}
            and packet["projection"] == projection and packet["required_available"] == plan.floor_bytes(key)
            and packet["route"] == plan.route(key), ("changed gate", LABEL(key)))


def failed(key, folders, note):
    """Validate an adjudicated failed attempt without treating it as a complete pair."""
    name = LABEL(key)
    path = pilot.path(key)
    status = Path(str(path)+".status")
    require(key not in BASE and note["state"] in {*FAILURES.values(), "invalid_or_partial"},
            "failure review")
    raw = path.read_bytes() if path.exists() else b""
    code = status.read_text().strip() if status.exists() else None
    require(note["sha256"] == main.sha(raw) and note["exit"] == code, "failure digest")
    require(code is None or (re.fullmatch("[1-9][0-9]{0,2}", code) and int(code)<=255),
            "malformed or successful exit in failure packet")
    active = []
    for folder, items in folders.items():
        require("decisions" in items, "orphan failure")
        decision, = items["decisions"]
        rec = main.load(decision)
        require(rec["label"] == name and rec["attempt"] == folder.name and rec["action"] == "start"
                and rec["pin"] == main.PIN and re.fullmatch("[0-9a-f]{40}", rec["rev"])
                and "verified" not in items and "verify-error" not in items, "failed identity")
        sheet = main.authorized(folder, name, rec["price"])
        main.bind(key, sheet, rec)
        # main.bind checks the reviewed RAM floor. The partial must still
        # match the actual host total recorded in the launch decision.
        if "nostart" in items:
            require(set(items) <= {"decisions","nostart","gate"} and
                    main.load(items["nostart"][0]) == dict(label=name, decision=main.sha(decision.read_bytes())),
                    "failed no-start")
            continue
        main.validate_start(folder, decision)
        require(rec["rev"] == note["rev"], "reviewed launch revision")
        for snap in items.get("inflight", []):
            prefix = snap.read_bytes()
            require(prefix and raw.startswith(prefix), ("orphan or changed inflight", snap))
        active.append(rec)
    require(len(active)==1 and note["attempt"]==active[0]["attempt"], "missing or duplicate failed start")
    lines = raw.splitlines()
    op = key[0]
    layout = ["fit"] + ([plan.p.PREP[op]] if op in plan.p.PREP else []) + [op]
    order = [("plan",0)] + [(s,i) for i in range(4) for s in layout]
    final = {}
    torn = False
    for j, line in enumerate(lines):
        try:
            row = json.loads(line)
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            require(j == len(lines)-1 and j>0 and not raw.endswith((b"\r",b"\n"))
                    and line.lstrip().startswith(b"{") and getattr(exc,"msg","")!="Extra data",
                    "malformed failure record")
            torn = True
            break
        require(isinstance(row,dict), "invalid failure row")
        if j == 0:
            require(row.get("stage")=="environment" and row.get("repeats")==4
                    and row.get("total")==active[0]["total"]
                    and all(row.get(k)==v for k,v in plan.p.configure(*key).items()), "failure key")
        elif row.get("stage")=="summary":
            require(j==len(lines)-1 and row.get("status") in {
                *FAILURES, "review", "wrong_machine", "unexpected_learner_in_plan", "instrument_error"
            }, "completed, unknown or misplaced failure summary")
            final = row
        else:
            require(j<=len(order) and (row.get("stage"),row.get("i"))==order[j-1],
                    "unexpected partial stage")
    if final:
        require(code in (None,"1") and
                note["state"] == FAILURES.get(final["status"], "invalid_or_partial"), "failure status")
    else:
        require(note["state"] in {"invalid_or_partial","external_stop"}, "incomplete failure")
    return dict(state=note["state"], review=note, final=final, retained_lines=len(lines), torn=torn)


def ledger(mode):
    index = main.evidence(full=True) if main.ROOT.exists() else {}
    extra = exceptions(map(json.loads, EXTRA.read_text().splitlines())) if EXTRA.exists() else {}
    states, records, cells = {}, {}, {}
    allowed = {LABEL(k) for k in pilot.SMOKE} | set(KEYS)
    for file in plan.p.RECORDS.glob("*.jsonl*"):
        stem = file.name.split(".")[0]
        require(stem in allowed and file.name in (stem+".jsonl", stem+".jsonl.status"),
                ("unexpected measurement", file))
    for key in [*pilot.SMOKE, *KEYS.values()]:
        name = LABEL(key)
        folders = index.get(name, {})
        note = extra.get(name)
        decisions = [main.load(items["decisions"][0]) for items in folders.values()
                     if "decisions" in items and "nostart" not in items]
        require(len(decisions)<=1, ("duplicate",name))
        for decision in decisions:
            project(key, decision, states, records)
        info = None
        if note and note["state"] not in {"budget_deferred", "blocked", "forecast_hold"}:
            item = failed(key, folders, note)
            state = item["state"]
        else:
            state, info = main.prior(key,index)
            require(state != "uncertain", ("uncertain start",name))
            item = dict(state="forecast_hold" if state=="hold" else state)
            if note:
                require(state=="pending" and key not in BASE, "contradictory disposition")
                if note["state"]=="blocked":
                    require(any(states[d] not in {"measured","pending"} for d in dependencies(key)),
                            "blocked without cause")
                elif note["state"]=="forecast_hold":
                    require(30*plan.GIB <= note["total"] <= 33*plan.GIB, "forecast RAM")
                    flag, calc = main.gate(key,states,records,note["total"])
                    require(flag=="hold" and note["projection"]==calc, "forecast")
                state = "hold" if note["state"]=="forecast_hold" else note["state"]
                item.update(state=note["state"],review=note)
        states[key] = state
        item.update(label=name, key=key, decisions=decisions, dependencies=list(map(LABEL,dependencies(key)))
                    if key not in pilot.SMOKE else [], call=CALL[key[0]], price_flag=plan.route(key))
        item["no_start_attempts"] = sorted(folder.name for folder, items in folders.items()
                                           if "nostart" in items)
        item["work_inputs"] = dict(n=key[3], p=key[4], encoded=plan.width(key), folds=2,
                                   repeats=2 if key[0]=="plot_repeats" else 1, jobs=1,
                                   operation=key[0], prep=plan.p.PREP.get(key[0]),
                                   source="probes/H2/post.py:inputs,operation")
        if info is not None:
            records[key] = info
            raw = pilot.path(key).read_bytes()
            require(main.sha(raw)==info["digest"], "changed receipt")
            env,*rows,end = map(json.loads,raw.splitlines())
            if decisions:
                require(decisions[0]["total"] == env["total"], "changed hardware")
            item.update(digest=info["digest"], **inspect(key, env, rows, end))
        elif key in BASE and (mode!="partial" or key in pilot.SMOKE):
            raise ValueError(("missing prerequisite",name))
        elif mode=="final":
            require(state!="pending",("missing disposition",name))
        if not info:
            item["operation"] = dict(regime=None,reasons=[item["state"]])
            if key[0] in ("balance","plot_balance"):
                item["conditional_all_eligible"] = balance_case(key[3],key[4],key[4])
        cells[key] = item
    return cells


def point(key, cell, axis):
    result = dict(label=LABEL(key), size=key[axis], state=cell["state"], **cell["operation"])
    if cell["state"]=="measured":
        if key[0] in ("plot_sensitivity", "plot_confounding"):
            prep = cell.get("preparation")
            result["preparation"] = prep
            if not prep or prep["regime"] is None:
                result.update(regime=None, reasons=result["reasons"]+["unresolved preparation"])
            elif result["regime"] is not None:
                result["regime"] = dict(render=result["regime"], prepared=prep["regime"])
        stats = cell["stages"][key[0]]
        result.update(overhead=stats["warm"]["overhead"], rise=stats["max_delta"])
    return result


def slope(points, metric):
    why = []
    if len(points)<3:
        why.append("fewer than three comparable sizes")
    if any(r[metric]<=0 for r in points):
        why.append("nonpositive value")
    if why:
        return dict(withheld=why)
    xs = [math.log(r["size"]) for r in points]
    ys = [math.log(r[metric]) for r in points]
    x, y = mean(xs), mean(ys)
    b = sum((a-x)*(v-y) for a,v in zip(xs,ys))/sum((a-x)**2 for a in xs)
    return dict(slope=b, intercept=y-b*x)


def segments(points):
    groups = []
    active = None
    for r in points:
        if r["regime"] is None:
            active = None
            continue
        if active is None or active[-1]["regime"] != r["regime"]:
            active = []
            groups.append(active)
        active.append(r)
    return [dict(contributors=[r["label"] for r in group], regime=group[0]["regime"],
                 sizes=[r["size"] for r in group], conditional_on="pinned default or specified policy",
                 overhead=slope(group,"overhead"), rise=slope(group,"rise")) for group in groups]


def summaries(cells):
    for k in KEYS.values():
        if plan.coord(k)!="P":
            continue
        if k[1]=="num":
            for axis, coords in ((3,"PACDN"),(4,"BCEW")):
                pts = [point(at(k,c),cells[at(k,c)],axis) for c in coords]
                yield dict(series=k[:3],axis="n" if axis==3 else "p",points=pts,
                           segments=segments(pts), extrapolation=None)
        else:
            series = [at(k,c) for c in "PABCDEJK"]
            measured = [x for x in series if cells[x]["state"]=="measured"]
            yield dict(series=k[:3],axis="categorical",
                       maxima=[LABEL(x) for x in measured if not any(
                           y!=x and y[3]>=x[3] and y[4]>=x[4] for y in measured)],
                       measured=list(map(LABEL,measured)), max_n=max((x[3] for x in measured),default=None),
                       max_encoded=max(map(plan.width,measured),default=None),
                       joint=[{field: cells[x].get(field) for field in ("label","state","decisions","review")}
                              for x in series[-2:]])


def run(mode):
    require(mode in {"check","partial","pilot","final"}, "mode")
    print(main.dump(dict(host=main.hardware(), mode=mode, pin=main.PIN)))
    from post_routes_checks import checks
    checks()
    print(main.dump(dict(controls="passed",keys=len(KEYS))))
    if mode=="check":
        return
    cells = ledger(mode)
    axes = list(summaries(cells))
    require(len(cells)==549 and Counter(r["axis"] for r in axes)=={"n":60,"p":60,"categorical":8},
            "inventory size")
    for k, cell in cells.items():
        print(main.dump(dict(section="smoke" if k in pilot.SMOKE else "key",**cell)))
    for row in axes:
        print(main.dump(row))
    print(main.dump(dict(mode=mode, dispositions=Counter(cells[k]["state"] for k in KEYS.values()),
                         unresolved=[LABEL(k) for k in KEYS.values() if cells[k]["operation"]["reasons"]],
                         review_price=[LABEL(k) for k in KEYS.values() if cells[k].get("review_price")],
                         readout="complete")))


if __name__=="__main__":
    mode, = sys.argv[1:]
    run(mode)
