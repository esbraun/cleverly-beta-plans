"""Read only immutable 1a records. No CausalStudy or learner calls."""
from copy import deepcopy
import json
import math
import os
from pathlib import Path
from statistics import median
import sys

import grouped_cell as g
from post_main import axis, dump, require, sha

h = g.h
ORDER = ("h1a-GL-raw-L0-1000-100", "h1a-GS-raw-L0-1000-100",
         "h1a-GL-cat-L0-10000-100", "h1a-GS-cat-L0-10000-100",
         "h1a-GL-cat-L1-10000-100", "h1a-GS-cat-L1-10000-100")
PRICES = (90, 90, 120, 120, 450, 450)


def manifest(keys, root):
    require(keys == ORDER and len(set(keys)) == 6, "manifest")
    historical = {g.main.LABEL(k) for k in g.main.KEYS.values()}
    require(set(keys).isdisjoint(historical), "collision")
    for path in root.rglob("*"):
        name = path.name.split(".", 1)[0]
        require(not any(name == k or name.endswith("-"+k) or name.startswith("inflight-"+k+"-")
                        for k in keys), "collision")


def proxy(key):
    cell = g.configure(key)
    args = cell["family"], cell["level"], axis.PILOT
    old = axis.read(*args)
    data = axis.path(*args).read_bytes()
    env, plan, *fits, end = map(json.loads, data.splitlines())
    require(old and not plan["calls"] and env["seed"] == 402 and env["n_folds"] == 2
            and env["cat"] == (h.cat if h.level == "L1" else None)
            and env["n_jobs"] == 1 and end["repeats"] == 4 and end["cold"] == fits[0]["wall"]
            and all(h.agrees(plan, r["actual"]) and len(r["fits"]) == r["actual"]
                    and 0 < r["learner"] <= r["wall"] and 0 < r["base"] <= r["peak"]
                    <= end["process_tree_peak"] for r in fits), key)
    require(all(end["warm"][k] == median(r[k] for r in fits[1:])
                for k in ("wall", "learner", "overhead")), "numeric warm")
    f = sum(r["wall"] for r in fits)
    u = old["elapsed"] - f
    require(0 < plan["wall"] <= u and 0 < old["peak"] < h.GIB
            and max(11, u) + 1.5*(1.48*f+30) <= PRICES[ORDER.index(key)], "reprice")
    return dict(key=key, sha256=sha(data), F=f, U=u, peak=old["peak"],
                walls=[r["wall"] for r in fits], fits=fits[0]["fits"])


def reference(key):
    import cleverly
    import numpy as np
    from cleverly.learners.crossfit import random_partition

    h.np, h.cl = np, cleverly
    g.configure(key)
    frame, design, target, _ = h.inputs()
    codes = np.arange(h.n) % 500
    np.random.default_rng(441).shuffle(codes)
    raw = h.n == 1000
    if not raw:
        codes //= 10
    levels = [f"c{i:03}" for i in range(500 if raw else 50)]
    indicators = [] if raw else [g.digest(codes == j) for j in range(1, 50)]
    names = [f"x{i}" for i in range(99)]
    generated = ["x99__"+name for name in levels[1:]]
    base = dict(names=names+generated, column="x99", levels=levels, dropped="c000",
                generated=generated, hashes=[g.digest(frame[k]) for k in names]+indicators)
    fields = dict(before=g.unchanged(frame), after=g.unchanged(frame), levels=levels,
                  labels=g.digest(codes), expected=indicators, design=repr(design), target=repr(target))
    folds = [[g.digest(a), g.digest(b)] for a, b in random_partition(h.n, 2, seed=402)]
    return fields, base, folds


def timing(r, n, q, level):
    require(0 < r["base"] <= r["peak"] and r["samples"] >= 2 and r["children"] >= 0
            and r["delta"] == r["peak"]-r["base"], "rss")
    unit = 8*max(n*q, math.prod(r["largest"]))
    require(r["design_bytes"] == unit and r["design_equiv"] == r["delta"]/unit, "design")
    if r["stage"] in ("frame", "audit"):
        return
    require(r["end"]-r["start"] == r["wall"] > 0 and r["raw_bytes"] == 8*n*100
            and 0 <= r["cpu_s"] <= 8*r["wall"] + .01, "wall or CPU")
    cursor, total = r["start"], 0.
    for a, b, k, method, m, width, used, weight in sorted(r["calls"]):
        require(r["start"] <= a < b <= r["end"] and k in ("G", "Q") and method in (
            "fit", "predict_proba" if k == "G" else "predict") and 0 < m <= n
            and q <= width <= q+(2 if h.family == "long" else 0)
            and used == (5 if level == "L0" else width) and weight in (None, m), "learner")
        total += max(0., b-max(a, cursor))
        cursor = max(cursor, b)
    require(total == r["learner"] and r["wall"]-total == r["overhead"] >= 0, "union")
    require(all(r["start"] <= t <= r["end"] for t, *_ in r["warnings"]), "warnings")
    require(r["largest"] == max((x[4:6] for x in r["calls"]),
                                key=math.prod, default=[0, 0]), "largest")


def refusal(r):
    require(r["status"] == "refused" and r["error"] == "DataError" and not r["calls"]
            and r["path"] == "construction" and "covariate 'x99' has 500 levels; encode it yourself "
            "(target/frequency encoding)" in r["message"], "raw")


def result(a, folds):
    require(a["method"] == "tmle" and a["folds"] == folds, "folds or method")
    params = a["params"]
    # CausalStudy._estimate_longitudinal narrows the public report to the contrast.
    require(len(params) == 1 and set(params) == set(a["estimates"]) and
            all(math.isfinite(v) for v in a["estimates"].values()), "parameters")
    (alias, (label, _, horizon)), = params.items()
    require(label == "always vs never" and alias.startswith("ate_regimen[always vs never")
            and (h.family == "long" or horizon == 2), "contrast")


def check(key, rows, ref, decision):
    env, *body, end = rows
    cell = g.configure(key)
    raw = h.n == 1000
    require(all(env[k] == v for k, v in cell.items()) and g.p.check_env(env)
            and env["stage"] == "environment" and env["cap"] == 3300 and env["poll"] == .01
            and end["stage"] == "summary" and 0 < end["elapsed"] < 3300, "environment")
    for gate in (decision, env["gate"]):
        require(gate["key"] == key and gate["revision"] == os.environ["GROUP_REV"]
                and gate["decision"] == "start" and gate["total"] == env["total"]
                and gate["available"] >= gate["floor"] == 4*h.GIB
                and g.p.check_env(gate["hardware"]["machine"]), "gate")
    fields, base, folds = ref
    fits, flags, warnings = [], [], []
    numeric = None if raw else proxy(key)
    peak, duration = 0, 0.
    for stage in ("plan", "estimate"):
        for i in range(1 if raw or stage == "plan" else 4):
            frame, r, audit = body[:3]
            del body[:3]
            for item, name in zip((frame, r, audit), ("frame", stage, "audit")):
                require(item["stage"] == name and item["i"] == i, "sequence")
                timing(item, h.n, cell["encoded"], h.level)
                peak = max(peak, item["peak"])
            require(all(frame[k] == v for k, v in fields.items()) and frame["status"] == "completed"
                    and audit["status"] == r["status"] and audit["wall"] > 0
                    and frame["numeric_s"] > 0 and frame["replace_s"] > 0, "fixture")
            duration += r["wall"] + audit["wall"] + frame["numeric_s"] + frame["replace_s"]
            first = min((c[0] for c in r["calls"]), default=None)
            warnings.append([stage, i, [[name, text, None if first is None else t < first]
                                      for t, name, text in r["warnings"]]])
            require(audit["pools"] and all(v == 1 for _, v in audit["pools"]), "thread pool")
            if raw:
                refusal(r)
                continue
            require(r["status"] == "completed" and r["path"] == stage
                    and audit["baseline"] == base, "encoding")
            if stage == "plan":
                require(not r["calls"] and audit["rendered"]
                        and 0 <= audit["min"] <= audit["max"], "preview")
                plan = audit
                continue
            result(audit, folds)
            actual = [[x[2], x[4], x[5]-48] for x in r["calls"] if x[3] == "fit"]
            require({x[0] for x in actual} == {"G", "Q"} and
                    {x[3] for x in r["calls"]} == {"fit", "predict", "predict_proba"}
                    and h.agrees(plan, len(actual)), "counts")
            if r["cpu_s"] > (1 if h.level == "L0" else 8)*r["wall"]:
                flags.append([i, "CPU exceeds intended concurrency"])
            if actual != numeric["fits"]:
                flags.append([i, "numeric fit pattern differs"])
            if r["design_equiv"] > 8:
                flags.append([i, "rise > 8 encoded design units"])
            fits.append(r)
        exit_row = body.pop(0)
        require(exit_row["stage"] == "exit" and exit_row["during"] == stage and
                exit_row["status"] == ("refused" if raw else "completed") and not exit_row["active"]
                and exit_row["returncode"] == 0 and 0 < exit_row["threads"]
                and peak <= exit_row["peak"] < env["total"]-3*h.GIB, "exit")
        peak = exit_row["peak"]
        if exit_row["threads"] > 8:
            flags.append([stage, "more than eight resident threads, inspect CPU use"])
    require(not body and duration <= end["elapsed"] and peak == end["peak"], "completion")
    report = dict(key=key, flags=flags, warnings=warnings, **end)
    if raw:
        return dict(report, refusals=2)
    return dict(report, cold=fits[0]["wall"], actual=[sum(x[3] == "fit" for x in r["calls"])
                                                     for r in fits],
                cpu_per_wall=[r["cpu_s"]/r["wall"] for r in fits],
                warm={k: median(r[k] for r in fits[1:]) for k in ("wall", "learner", "overhead")},
                raw_units=[r["delta"]/r["raw_bytes"] for r in fits],
                supplied_units=[r["delta"]/(8*math.prod(r["largest"])) for r in fits])


def rejected(reason, fn, *args):
    try:
        fn(*args)
    except ValueError as error:
        require(str(error) == reason, ("wrong rejection", reason, str(error)))
        return
    raise RuntimeError(("plant admitted", reason))


def receipt_match(saved, computed):
    require(saved == computed, "receipt mismatch")


def receipt_checks(saved, computed):
    receipt_match(saved, computed)
    if "warm" in saved:
        changed = deepcopy(saved)
        changed["warm"]["wall"] += 1
        rejected("receipt mismatch", receipt_match, changed, computed)


def verify(directory, key):
    prefix = directory / key
    require(prefix.with_suffix(".status").read_bytes() == b"0\n"
            and prefix.with_suffix(".started").read_text().split()[0] == key
            and not prefix.with_suffix(".stderr").read_bytes()
            and not prefix.with_suffix(".gate.stderr").read_bytes(), "custody")
    data = prefix.with_suffix(".jsonl").read_bytes()
    rows = list(map(json.loads, data.splitlines()))
    decision = json.loads(prefix.with_suffix(".gate").read_bytes())
    ref = reference(key)
    report = controls(key, rows, ref, decision)
    return dict(report, sha256=sha(data), gate_sha256=sha(prefix.with_suffix(".gate").read_bytes()),
                controls="passed")


def controls(key, rows, ref, decision):
    report = check(key, rows, ref, decision)

    def plant(reason, index, **overrides):
        changed = deepcopy(rows)
        changed[index].update(overrides)
        rejected(reason, check, key, changed, ref, decision)
        if h.n == 1000 and index in (2, 6):
            seen = []

            def fake(stage):
                seen.append(stage)
                j = 1 if stage == "plan" else 5
                return changed[j+1]["status"], changed[j:j+3]

            rejected("raw dispatch", g.dispatch, True, fake)
            require(seen == (["plan"] if index == 2 else ["plan", "estimate"]), "dispatch order")

    rejected("environment", check, key, rows[:-1], ref, decision)
    plant("fixture", 1, after={})
    plant("fixture", 1, labels="raw/grouped swap")
    raw = h.n == 1000
    n, q = h.n, rows[0]["encoded"]
    preview = rows[2]
    plant("raw" if raw else "preview", 2, learner=preview["wall"], overhead=0.,
          largest=[n//2, q], calls=[[preview["start"], preview["end"], "G", "fit", n//2, q,
                                    5 if h.level == "L0" else q, None]])
    if raw:
        plant("raw", 6, path="estimate")
        plant("raw", 2, path="plan")
        plant("raw", 2, error="MethodConfigurationError")
        plant("raw", 2, message=preview["message"].replace("500 levels", "499 levels"))
        plant("raw", 2, message="covariate 'x99' has 500 levels")
        plant("raw", 2, message=preview["message"].replace("x99", "x98"))
    else:
        b = deepcopy(rows[3]["baseline"])
        b["dropped"] = "c001"
        plant("encoding", 3, baseline=b)
        b = deepcopy(rows[7]["baseline"])
        import numpy as np
        codes = np.random.default_rng(441).permutation(np.arange(h.n) % 500)//10
        b["hashes"][99:] = [g.digest(np.roll(codes == j, 1)) for j in range(1, 50)]
        plant("encoding", 7, baseline=b)
        calls = deepcopy(rows[6]["calls"])
        calls[0][6] += 1
        plant("learner", 6, calls=calls)
        plant("folds or method", 7, folds=[])
        plant("contrast", 7, params={next(iter(rows[7]["params"])): ["never vs always", None, 2]})
    return report


def read(directory):
    reports = []
    for key in ORDER:
        receipt = verify(directory, key)
        require(not (directory / (key+".verify.stderr")).read_bytes(), "reader stderr")
        saved = json.loads((directory / (key+".receipt")).read_bytes())
        receipt_checks(saved, receipt)
        reports.append(receipt)
    return reports


if __name__ == "__main__":
    mode, folder, *args = sys.argv[1:]
    directory = Path(folder)
    if mode == "prepare":
        # No current key files exist at prepare. Later modes read this attempt's files.
        manifest(g.KEYS, Path("runs"))
        from grouped_fixtures import preflight
        print(dump(dict(order=ORDER, prices=PRICES, numeric=[proxy(k) for k in ORDER[2:]],
                        synthetic=preflight(sys.modules[__name__]))))
    elif mode == "gate":
        print(dump(g.gate(args[0])))
    elif mode == "verify":
        print(dump(verify(directory, args[0])))
    elif mode == "read":
        print(dump(read(directory)))
    else:
        raise ValueError(mode)
