"""GCE-only H2 tables from immutable receipts. No pricing, launch or fit entry point."""
from collections import Counter
import json
import math
from pathlib import Path
import re
from statistics import median
import sys

import post_main as main
import post_main_plan as plan
import post_routes as routes
from post_main_plan import KEYS, LABEL, at, pilot, require
from post_routes_work import components

APPROVALS = Path("runs/H-post-approvals.jsonl")
FIRST = dict(attempt="scale-post-main-run-a", price_job="scale-post-main-price-a", quote=3,
             rev="c9d693b52d106cef13ec4559bf662cb91378f9aa",
             sha256="5ed26a1adbc7b0d2816ccf4e062c188105b1f0e119f00abcbdda818dd2502418",
             short_sha256="fb42e7cb1b448d7f63c756247710095f90da901a0fb985d50d2802b6a1502ae0",
             review="reviews/H-post-price-a.md")
R1 = set(plan.BATCH["R1"])
FAILED = {*routes.FAILURES.values(), "invalid_or_partial"}
UNMEASURED = {"budget_deferred", "forecast_hold", "blocked"}


def unique(pairs):
    row = dict(pairs)
    require(len(row) == len(pairs), "duplicate JSON field")
    return row


def rows(path):
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            obj = json.loads(line, object_pairs_hook=unique)
            require(isinstance(obj, dict), path)
            yield obj


def approvals(extra):
    result = {}
    for a in [FIRST, *extra]:
        require(set(a) == set(FIRST) and a["attempt"] not in result
                and re.fullmatch("scale-post-main-run-[a-z0-9-]+", a["attempt"])
                and re.fullmatch("scale-post-main-price-[a-z0-9-]+", a["price_job"])
                and re.fullmatch("[0-9a-f]{40}", a["rev"])
                and all(re.fullmatch("[0-9a-f]{64}", a[k]) for k in ("sha256", "short_sha256"))
                and type(a["quote"]) is int and a["quote"] >= 1 and a["review"].strip(),
                "duplicate or malformed approval")
        result[a["attempt"]] = a
    return result


def host(job):
    require(re.fullmatch(r"scale-post-main-(?:price|run|check|inventory)-[a-z0-9-]+", job),
            "host identity")
    header, *keys, footer = rows(main.ROOT / job / "check.jsonl")
    env = header["machine"]
    require(footer == dict(done=True, counts=plan.GROUPS, controls="passed")
            and [k["label"] for k in keys] == list(KEYS)
            and env["pin"] == main.PIN and plan.p.check_env(env), "main check packet")
    main.check_ram(plan.PRICE_RAM, env["total"])
    return env["total"]


def notes(source):
    extra = routes.exceptions(source)
    for name, d in extra.items():
        fields = {"label", "state", "review", "reason"}
        state = d["state"]
        require(KEYS[name] not in routes.BASE and state in FAILED | UNMEASURED, "invalid exception")
        if state == "forecast_hold":
            fields.update(("host_job", "total", "projection"))
            main.check_ram(plan.PRICE_RAM, d["total"])
            require(type(d["total"]) is int and d["total"] == host(d["host_job"]), "wrong hold host")
        if state in FAILED:
            fields.update(("rev", "attempt", "sha256", "exit"))
        require(set(d) == fields, "exception fields")
    return extra


def scripts(short_digest):
    # Compare the original dispatcher's reviewed digest, never substitute today's dispatcher.
    files = [Path("probes/H2") / f"{s}.py" for s in
             ("post", "post_cells", "post_main", "post_main_checks", "post_main_plan", "post_routes_work")]
    files += [Path("probes/H1") / f"{s}.py" for s in ("axis", "axis_release", "ladder")]
    files.append(Path("briefs/H-post-main.sh"))
    return {**{p.name: main.sha(p.read_bytes()) for p in files}, "short.sh": short_digest}


def validate_quote(a, quote, sheet, sources, prerequisites, order):
    # Plain dictionary equality would accept e.g. an altered integer as a floating-point value.
    require(quote == dict(sha256=a["sha256"], sheet=sheet)
            and main.fingerprint(quote["sheet"]) == a["sha256"] and sheet["schema"] == 2
            and sheet["pin"] == main.PIN and sheet["total"] == plan.PRICE_RAM
            and sheet["scripts"] == sources and sheet["prerequisites"] == prerequisites,
            "changed reviewed quote")
    main.validate_sheet(sheet, a["sha256"], sheet["budget"]["hours"])
    require(order == [LABEL(k) for k in plan.select(sheet["spec"])]
            == [c["label"] for c in sheet["cells"]], "changed order")


def check_job(a, cells, index, prerequisites):
    name = a["attempt"]
    folder = main.ROOT / name
    for job in (name, a["price_job"]):
        env = Path(f"runs/wave-{job}.txt").read_text().splitlines()[0]
        require(env.split() == [main.PIN, a["rev"]], "wrong approval revision")
    quote = next((x for i, x in enumerate(rows(main.ROOT / a["price_job"] / "price.jsonl"), 1)
                  if i == a["quote"]), None)
    sheet, = rows(folder / "reviewed.json")
    order = (folder / "order").read_text().splitlines()
    validate_quote(a, quote, sheet, scripts(a["short_sha256"]), prerequisites, order)
    total = host(name)
    attempted = {label for label, jobs in index.items() if folder in jobs}
    require(attempted == set(order[:len(attempted)]), "decisions outside order prefix")
    for i, label in enumerate(order[:len(attempted)]):
        key = KEYS[label]
        items = index[label][folder]
        decision, = rows(items["decisions"][0])
        require(decision["rev"] == a["rev"] and decision["price"] == a["sha256"]
                and decision["total"] == total, "launch mismatch")
        if "nostart" in items:
            # The original ledger checks marker identity. Also recheck this unused gate.
            data = {k: main.verified(k) for k in plan.dependencies(key)}
            routes.project(key, decision, dict.fromkeys(data, "measured"), data)
        if "nostart" in items or cells[key]["state"] in FAILED:
            require(i == len(attempted) - 1, "decision after stop")
    return dict(a, ordered=len(order), decisions=len(attempted), total=total)


def orders(cells):
    index = main.evidence(full=True)
    folders = {d.name for jobs in index.values() for d in jobs}
    folders.update(p.parent.name for pattern in ("*/reviewed.json", "*/order")
                   for p in main.ROOT.glob(pattern))
    authorized = approvals(rows(APPROVALS) if APPROVALS.exists() else [])
    require(folders == set(authorized), "missing or stale order approval")
    prerequisites = {LABEL(k): cells[k]["digest"] for k in routes.BASE}
    return [check_job(a, cells, index, prerequisites) for a in authorized.values()]


def inventory(mode, cells, jobs, extra):
    require(set(cells) == set(KEYS.values()) | set(pilot.SMOKE)
            and all(cells[k]["label"] == LABEL(k) and cells[k]["key"] == k for k in cells),
            "incomplete or mislabeled product")
    require(all(cells[k]["state"] == "measured" for k in routes.BASE), "missing original")
    require(extra == {v["label"]: v["review"] for v in cells.values() if "review" in v},
            "stale dispositions")
    for k, cell in cells.items():
        state = cell["state"]
        note = extra.get(LABEL(k))
        if note is not None:
            require(state == note["state"] and state in FAILED | UNMEASURED,
                    ("contradictory review", LABEL(k)))
            if state in UNMEASURED:
                require(not cell.get("decisions"), "exception duplicates a decision")
        elif state not in {"measured", "pending"}:
            action = {"forecast_hold": "hold", "blocked": "blocked"}.get(state)
            require(action and [d["action"] for d in cell.get("decisions", [])] == [action],
                    ("missing independent disposition", LABEL(k)))
    counted = {level: Counter(cells[k]["state"] for k in KEYS.values() if k[2] == level)
               for level in ("L0", "L1")}
    for counts in counted.values():
        require(sum(counts.values()) == 272 and set(counts) <= FAILED | UNMEASURED | {"measured", "pending"}
                and (mode != "final" or not counts["pending"]), "open or invalid ledger")
    if mode == "r1":
        require(not extra and len(jobs) == 1 and jobs[0]["attempt"] == FIRST["attempt"]
                and jobs[0]["decisions"] == 2 and all(
                    cells[k]["state"] == ("measured" if plan.coord(k) == "P" else "pending")
                    for k in KEYS.values()), "expected only 66 + 2")
    return counted


def stage(batch):
    for r in batch:
        require(all(type(r[k]) is int and r[k] >= 0 for k in
                    ("i", "actual", "calls", "refits", "base", "peak", "delta", "design_bytes"))
                and all(type(x) is int and x > 0 for x in
                        [*(fit[3] for fit in r["fits"]), *r["fits_by_refit"]])
                and all(k.strip() and type(v) is int and v > 0 for k, v in r["warnings"].items())
                and all(math.isfinite(r[k]) for k in ("wall", "learner", "overhead"))
                and r["peak"] - r["base"] == r["delta"] and r["base"] > 0,
                "invalid clock, count, warning or peak")
    stats = components(batch)
    for k in ("calls", "actual", "refits", "base", "peak", "delta", "design_bytes", "warnings"):
        stats[k + "_by_repeat"] = [r[k] for r in batch]
    stats["totals"] = {k: sum(r[k] for r in batch) for k in ("calls", "actual", "refits", "learner")}
    return stats


def distinct(values):
    return list({main.dump(v): v for v in values}.values())


def pairs(key, cell, batches):
    tool = batches[key[0]]
    fit = batches["fit"]
    require(len(fit) == len(tool) == (1 if key in pilot.SMOKE else 4)
            and all(f["actual"] > 0 and f["learner"] > 0 and f["estimates"] > 0
                    and math.isfinite(f["first"]) and f["i"] == r["i"] == i
                    and r["refits"] == plan.p.REFITS.get(key[0], 0)
                    for i, (f, r) in enumerate(zip(fit, tool))), "unpaired full fit")
    ratios = [(r["wall"] / max(1, r["refits"])) / f["wall"] for f, r in zip(fit, tool)]
    warm = median(ratios[1:]) if len(ratios) > 1 else None
    require(ratios == [v["ratio"] for v in cell["paired"]] and warm == cell["warm_ratio"],
            "changed paired comparison")
    return dict(ratios=ratios, above_one=[i for i, r in enumerate(ratios) if r > 1],
                warm_ratio=warm, warm_above_one=None if warm is None else warm > 1)


def work(cell):
    # Deduplicate payloads across repeats without losing which repeat took which path.
    result = {}
    for r in cell["routes"]:
        if r["stage"] in ("plan", "fit"):
            continue
        item = {k: v for k, v in r.items() if k != "i"}
        result.setdefault(r["stage"], []).append(item)
    return {s: [dict(repeats=[i for i, r in enumerate(group) if v == r], **v)
                for v in distinct(group)] for s, group in result.items()}


def summarize(key, cell):
    result = {k: cell[k] for k in ("label", "key", "state", "dependencies", "call", "price_flag",
              "no_start_attempts", "review", "final", "retained_lines", "torn", "digest", "elapsed",
              "peak", "alerts", "review_price", "unpriced_reasons", "outcome", "conditional_all_eligible")
              if k in cell}
    result["encoded"] = plan.width(key)
    result["decisions"] = [{k: v for k, v in d.items() if k != "inputs"} for d in cell["decisions"]]
    if cell["state"] != "measured":
        return result
    batches = {}
    for r in cell["observed"]:
        batches.setdefault(r["stage"], []).append(r)
    result["stages"] = {s: stage(batch) for s, batch in batches.items()}
    if key[1] == "raw":
        result["outcome"] = "expected_refusal"
        return result
    result.update(pairs(key, cell, batches), work=work(cell), checks=cell["checks"])
    if key[0] == "refute":
        result["serial_block_model_fits"] = cell["serial_block_model_fits"]
    if key in R1:
        result["scenario_only"] = {
            c: plan.admission(at(key, c), lambda k: cell if k == key else None,
                              cell["environment"]["total"]) for c in "AB"}
    return result


def axis_point(k, cell, axis):
    pt = routes.point(k, cell, axis)
    if cell["state"] == "measured":
        fits = distinct([[r["actual"], r["calls"], r["estimates"]]
                         for r in cell["observed"] if r["stage"] == "fit"])
        pt["fit_counts"] = fits
        if len(fits) != 1:
            pt.update(regime=None, reasons=[*pt["reasons"], "paired fit counts disagree"])
        elif pt["regime"] is not None:
            pt["regime"] = dict(operation=pt["regime"], fit_counts=fits[0])
    return pt


def differences(left, right):
    if any(c["state"] != "measured" for c in (left, right)):
        return ["gap"]
    changed = []
    for field in ("operation", "preparation"):
        if left[field] != right[field]:
            changed.append(field)
    for name, fn in (
        ("counts", lambda r: (r["stage"], r["actual"], r["calls"], r["refits"], r.get("estimates"))),
        ("warnings", lambda r: r["warnings"]),
        ("payload", lambda r: {k: r.get(k) for k in
                              ("reports", "rows", "tests", "axes", "drawn", "cells", "returned")}),
    ):
        if list(map(fn, left["observed"])) != list(map(fn, right["observed"])):
            changed.append(name)
    if any(c["unpriced_reasons"] for c in (left, right)):
        changed.append("unresolved")
    return changed


def axes(cells):
    for summary in routes.summaries(cells):
        op, kind, level = summary["series"]
        if kind == "cat":
            summary["joint"] = [{k: r[k] for k in ("label", "state")} for r in summary["joint"]]
            edges = [(x, y) for y in cells if y[:3] == (op, kind, level) and y in KEYS.values()
                     for x in plan.dependencies(y) if x[:3] == y[:3] and x not in pilot.SMOKE]
        else:
            keys = [KEYS[r["label"]] for r in summary["points"]]
            axis = 3 if summary["axis"] == "n" else 4
            points = [axis_point(k, cells[k], axis) for k in keys]
            summary.update(points=points, segments=routes.segments(points))
            edges = zip(keys, keys[1:])
        summary["changes"] = [[LABEL(x), LABEL(y), reasons] for x, y in edges
                              if (reasons := differences(cells[x], cells[y]))]
        yield summary


def report(mode):
    extra = notes(rows(routes.EXTRA) if routes.EXTRA.exists() else [])
    cells = routes.ledger("final" if mode == "final" else "pilot")
    jobs = orders(cells)
    counts = inventory(mode, cells, jobs, extra)
    entries = {k: summarize(k, c) for k, c in cells.items()}
    tables = list(axes(cells))
    require(Counter(t["axis"] for t in tables) == {"n": 60, "p": 60, "categorical": 8}
            and len({(*t["series"], t["axis"]) for t in tables}) == 128, "wrong axis coverage")
    fits = Counter(metric for t in tables for s in t.get("segments", [])
                   for metric in ("overhead", "rise") if "slope" in s[metric])
    require(mode != "r1" or not fits, "slope from P")
    flags = Counter()
    warnings = Counter()
    for key in KEYS.values():
        entry = entries[key]
        flags.update(a[2] for a in entry.get("alerts", []))
        for r in cells[key].get("observed", []):
            warnings.update(r["warnings"])
    for k, entry in entries.items():
        print(main.dump(dict(section="smoke" if k in pilot.SMOKE else "key", **entry)))
    for table in tables:
        print(main.dump(table))
    print(main.dump(dict(readout="complete", mode=mode,
                         analysis="final" if mode == "final" else "partial",
                         dispositions=counts, approvals=jobs, slopes=fits, alerts=flags,
                         warning_counts=warnings,
                         unresolved_measured=[LABEL(k) for k in KEYS.values()
                                              if cells[k].get("unpriced_reasons")],
                         review_price=[LABEL(k) for k in KEYS.values() if cells[k].get("review_price")])))


def run(mode):
    require(mode in ("check", "r1", "partial", "final"), "reader mode")
    print(main.dump(dict(host=main.hardware(), pin=main.PIN, mode=mode)), flush=True)
    from post_routes_checks import checks
    import post_final_checks
    checks()
    post_final_checks.checks(sys.modules[__name__])
    print(main.dump(dict(controls="passed", keys=len(KEYS))), flush=True)
    if mode != "check":
        report(mode)


if __name__ == "__main__":
    mode, = sys.argv[1:]
    run(mode)
