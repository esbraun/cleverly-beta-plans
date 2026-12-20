"""Read-only validation, capacity estimates and decisions for the wide B2 probes."""
import ast
from copy import deepcopy
import hashlib
from importlib.metadata import version
import json
import math
from pathlib import Path
import platform
from statistics import mean
import sys

import numpy as np


ROOT = Path("runs/B2-wide")
PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
P = 10_000
GIB = 2**30
NORMAL = (100_000, 300_000, 1_000_000)
COUNTS = dict(ate=4, ep=8, rule=4, gain=4, rank=12, refute=4)
ARMS = ["ate[1.0 vs 0.0]", "ate[2.0 vs 0.0]"]
TESTS = ("placebo", "random_common_cause", "subset")
FILES = {
    "wide.py": "7370fd97eee0228916a5619b9cb35a038906c9aff4ec5bbbc822d6a8bd7441aa",
    "wide_cell.py": "1cf48835cd881069e3faab37c3493344cedd2a6f36cad2b144c49b3f521b96b1",
    "wide_preview.py": "8562db77c1bed4bf98b4e6b239b2e92e24488d145f3c88ac0ab7921dfbe604e4",
}
PRIMARY = dict(n_folds=2, n_jobs=1, random_state=119)
STREAMS = dict(SEED=119, GAIN_SEED=917311, MULTIPLIER_SEED=917312, REFUTE_SEED=917313)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def path(n, stage, suffix):
    return ROOT / f"{n}-{stage}.{suffix}"


def records(n, stage):
    return [json.loads(line) for line in path(n, stage, "jsonl").read_text().splitlines()]


def one(rows, event):
    row, = (r for r in rows if r["event"] == event)
    return row


def same_arms(x, y):
    return len(x) == len(y) == 2 and all(
        math.isfinite(a) and math.isfinite(b) and abs(a-b) <= 1e-10
        for a, b in zip(x, y))


def expected_calls(stage):
    fit = "ate" if stage == "refute" else stage
    opts = dict(PRIMARY)
    if stage == "gain":
        opts.update(random_state=917311)
    elif stage == "rank":
        opts.update(multiplier_seed=917312)
    elif stage == "rule":
        opts.update(fold_evaluation=True)
    calls = []
    if stage == "ate":
        calls.extend([("unbounded_plan", PRIMARY), ("unbounded", PRIMARY)])
    calls.extend([(fit+"_plan", opts), (fit, opts)])
    if stage in ("ate", "refute"):
        full = dict(estimand=ARMS[1], random_state=917313)
        sample = dict(full, sample_limit=2000, n_replicates=20)
        calls.extend([("refits_full", full), ("refits_sample", sample)])
        if stage == "refute":
            calls.append(("refute_sample_only", sample))
    return calls


def validate_options(rows, n, stage):
    amended = n == 1_000_000 or (stage == "refute" and n != P)
    actual = []
    for i, row in enumerate(rows):
        if row["event"] == "forward":
            require(i > 0 and rows[i-1]["event"] == "start"
                    and rows[i-1]["name"] == row["name"], "misplaced call")
            actual.append((row["name"], row["options"]))
    require(actual == (expected_calls(stage) if amended else []), "forwarded settings drift")


def validate(rows, n, stage, pilot):
    env, end = rows[0], rows[-1]
    for key in ("pin", "python", "versions", "threads", "cpus", "total",
                "poll_s", "reserve", "tree_cap"):
        if key == "total":  # GCP physical totals can differ slightly between hosts.
            require(30*GIB <= env[key] <= 33*GIB, "host size")
        else:
            require(env[key] == pilot[0][key], "environment drift: "+key)
    require(env["event"] == "environment" and env["pin"] == PIN and env["stage"] == stage
            and env["n"] == n and env["p"] == 300 and env["cpus"] == 8
            and env["cap_s"] == (1140 if n == P else 3450), "wrong assignment")
    require(end["event"] == "exit" and end["code"] == end["child_returncode"] == 0
            and end["samples"] > 0 and 0 < end["tree_peak_bytes"] < 24*GIB
            and end["min_available"] >= 5*GIB, "terminal status or memory")
    law = one(rows, "law")
    for key in ("seed", "cat", "options", "p", "population_ate", "oracle"):
        require(law[key] == one(pilot, "law")[key], "law drift: "+key)
    require(law["seed"] == law["cat"]["random_seed"] == 119 and law["options"] == PRIMARY,
            "data, CatBoost or base options changed")
    validate_options(rows, n, stage)
    require(law["n"] == sum(law["arms"]) == n and len(law["arms"]) == 3, "row count")
    fits = COUNTS[stage]
    draws = 3 if n == P else 20
    total = fits + (4*(3*draws+1) if stage == "refute" else 0)
    final = one(rows, "completed")
    require(rows[-2] == final and not final["failures"] and final["fits"] == total,
            "incomplete fit count")
    starts = [r for r in rows if r["event"] == "cat_start"]
    stops = [r for r in rows if r["event"] == "cat_finish"]
    indices = [i for i in range(1, total+1) if i <= 12 or i % 10 == 0]
    require([r["index"] for r in starts] == [r["index"] for r in stops] == indices,
            "missing metered CatBoost events")
    require(all(x["shape"][1] >= 300 for x in starts) and
            sum(x["shape"][0] for x in starts[:2]) == n, "learner dimensions")
    require(one(rows, "budget")["fits"] == fits, "base learner plan")
    steps = [r for r in rows if r["event"] == "end"]
    timing = {r["name"]: r["seconds"] for r in steps}
    require([r["name"] for r in rows if r["event"] == "start"] == list(timing)
            and len(timing) == len(steps) and sum(r["fits"] for r in steps) == total
            and all(r["warning_count"] == sum(r["warnings"].values()) for r in steps),
            "step, fit or warning records")
    checks = {r["name"]: r for r in rows if r["event"] == "check"}
    expected = {r["name"] for r in pilot if r["event"] == "check"}
    expected_steps = {r["name"] for r in pilot if r["event"] == "end"}
    if n != P and stage == "ate":
        expected |= {"full_refits", "sample_refits"}
        expected_steps |= {"refits_full", "refits_sample"}
    require(set(checks) == expected and set(timing) == expected_steps and
            all(r["ok"] is True for r in rows if r["event"] == "check"), "checks")
    refusals = [r for r in rows if r["event"] == "refusal"]
    require(all(r["expected"] for r in refusals) and
            [r["name"] for r in refusals] ==
            [r["name"] for r in pilot if r["event"] == "refusal"], "refusal drift")
    if stage == "refute" or (stage == "ate" and n != P):
        require([(r["scope"], r["refits"], r["learners"]) for r in rows
                 if r["event"] == "refit_plan"] ==
                [("full", 60, 240), ("sample", 3*draws+1, 4*(3*draws+1))], "preview")
    if stage == "refute":
        if n != P:
            # The pinned library uses child tag 5 for sampling.
            child = np.random.SeedSequence([917313, 5]).spawn(1)[0]
            result = one(rows, "refutation")
            require(result["random_state"] == 917313
                    and result["sample_seed"] == int(child.generate_state(1)[0]),
                    "returned refutation and sample streams")
        tests = one(rows, "refutation")["tests"]
        require({t["name"]: len(t["estimates"]) for t in tests} == dict.fromkeys(TESTS, draws)
                and len(tests) == 3 and not any(t["failures"] for t in tests), "sample counts")
    arm = None
    if stage in ("ate", "refute"):
        arm = checks["arm_rows"]["observed"]
    if stage == "rank":
        if n == 1_000_000:
            result = one(rows, "rank")
            require((result["multiplier_seed"], result["multiplier_draws"]) == (917312, 10000),
                    "returned ranking stream")
        effects = {name: value for (candidate, name), value in one(rows, "rank")["observed"]
                   if candidate == "a"}
        arm = [effects[key] for key in ARMS]
    if arm is not None:
        require(same_arms(arm, arm), "arm estimates")
    fit_s = sum(r["seconds"] for r in stops[:fits])
    base = "ate" if stage == "refute" else stage
    return dict(n=n, stage=stage, digest=one(rows, "input")["digest"], arms=arm, fits=total,
                wall=end["elapsed_s"], fit_s=fit_s, main_call_less_fit_s=timing[base]-fit_s,
                peak=end["tree_peak_bytes"], steps=timing)


def read(n, stage):
    require(path(n, stage, "status").read_text().strip() == "0", "outer status")
    require(path(n, stage, "time").stat().st_size > 0 and
            path(n, stage, "stderr").is_file(), "missing raw checkpoint")
    return validate(records(n, stage), n, stage, records(P, stage))


def cross(record):
    n = record["n"]
    compared = []
    for stage in COUNTS:
        status = path(n, stage, "status")
        if stage == record["stage"] or not status.exists() or status.read_text().strip() != "0":
            continue
        sibling = read(n, stage)
        require(record["digest"] == sibling["digest"], "customer input drift")
        if record["arms"] is not None and sibling["arms"] is not None:
            require(same_arms(record["arms"], sibling["arms"]), "native ATE drift")
            compared.append(stage)
    return compared


def slope(records, key):
    x = [math.log(r["n"]) for r in records]
    y = [math.log(r[key]) for r in records]
    return (sum((a-mean(x))*(b-mean(y)) for a, b in zip(x, y)) /
            sum((a-mean(x))**2 for a in x))


def allowed(t, peak):
    return 1.10*t <= 3450 and peak <= 22*GIB


def plan(n, stage):
    require(stage in COUNTS and stage != "refute", "wrong primary stage")
    prior = [read(P, stage)]
    if n == 30000:
        # Only with explicit fallback instructions, after the 100k attempt.
        require(path(100000, stage, "status").is_file(), "not a fallback")
    else:
        require(n in NORMAL, "wrong size")
        prior.extend(read(k, stage) for k in NORMAL if k < n)
    last = prior[-1]
    m = n / last["n"]
    slopes = {}
    if len(prior) == 1:
        extra = .143 if stage == "ate" else 0
        seconds = 8 + last["fit_s"]*m**.590147 + m*(
            max(0, last["wall"]-8-last["fit_s"]) + extra)
        peak = GIB + 7*n*300*8
    else:
        for key in ("wall", "fit_s", "peak"):
            slopes[key] = [slope(prior, key), slope(prior[-2:], key)]
        seconds = last["wall"] * m**max(.60, *slopes["wall"])
        peak = max(last["peak"] * m**max(0, *slopes["peak"]),
                   .5*GIB + m*(last["peak"]-.5*GIB))
    return dict(launch=allowed(seconds, peak), n=n, stage=stage, sizes=[r["n"] for r in prior],
                exponents_all_last_two=slopes, extrap_seconds=seconds, extrap_peak=peak)


def sampled_plan():
    pilot = read(P, "refute")
    sample_s = pilot["steps"]["refute_sample_only"]*61/10
    choices = []
    for n in (1000000, 300000, 100000, 30000):
        status = path(n, "ate", "status")
        if not status.exists() or status.read_text().strip() != "0":
            continue
        r = read(n, "ate")
        # Retain input generation, checksums, planning and all common setup.
        setup = r["wall"] - sum(r["steps"][k] for k in
                               ("diagnose", "evalue", "ovb", "forest", "save_load"))
        peak = max(pilot["peak"], r["peak"]) + GIB
        seconds = setup + sample_s
        choices.append(dict(n=n, setup_s=setup, extrap_seconds=seconds,
                            extrap_peak=peak, fits_budget=allowed(seconds, peak)))
    n = next((c["n"] for c in choices if c["fits_budget"]), None)
    return dict(launch=n is not None, n=n, stage="refute", options=choices,
                pilot_n=P, sample_n=2000, sampled_refits=61, extrap_sample_seconds=sample_s)



def stream_control():
    # Read the actual literals without importing the worker or calling a fit.
    tree = ast.parse(Path("probes/B2/wide_cell.py").read_text())
    roots = {target.id: ast.literal_eval(stmt.value) for stmt in tree.body
             if isinstance(stmt, ast.Assign) for target in stmt.targets
             if isinstance(target, ast.Name) and target.id in STREAMS}
    require(roots == STREAMS and len(set(roots.values())) == 4, "stream declaration")
    size = 32
    x = np.random.default_rng(roots["SEED"]).uniform(-1, 1, size)
    bottom = set(sorted(range(size), key=x.__getitem__)[:size//2])
    out = dict(roots=roots, n=size, full_mean=float(x.mean()),
               bottom_mean=float(x[sorted(bottom)].mean()))
    for label, seed in (("legacy", roots["SEED"]), ("amended", roots["GAIN_SEED"])):
        keys = np.random.default_rng(seed).random((1, size))[0]
        chosen = set(np.argsort(keys)[:size//2].tolist())
        identity = bool(np.array_equal(x, 2*keys-1))
        require(identity == (label == "legacy") and (chosen == bottom) == (label == "legacy"),
                "first positional mask: "+label)
        out[label] = dict(affine=identity, bottom_overlap=len(chosen & bottom),
                          first_mask_mean=float(x[sorted(chosen)].mean()))
    return out


def option_controls():
    rejected = 0
    for stage in COUNTS:
        n = 300000 if stage == "refute" else 1000000
        rows = []
        for name, options in expected_calls(stage):
            rows.append(dict(event="start", name=name))
            rows.append(dict(event="forward", name=name, options=options.copy()))
        validate_options(rows, n, stage)
        for i in range(1, len(rows), 2):
            for key in ("random_state", "multiplier_seed"):
                if key not in rows[i]["options"]:
                    continue
                bad = deepcopy(rows)
                opts = bad[i]["options"]
                opts[key] = 119 if opts[key] != 119 else 917311
                try:
                    validate_options(bad, n, stage)
                except ValueError:
                    rejected += 1
                    continue
                raise RuntimeError("seed mutation survived: "+stage+" "+bad[i]["name"])
    return rejected


def controls():
    for file, expected in FILES.items():
        data = (Path("probes/B2") / file).read_text().encode()
        require(hashlib.sha256(data).hexdigest() == expected, "driver change: "+file)
    env = records(P, "ate")[0]
    require(platform.python_version() == env["python"] and
            all(version(k) == v for k, v in env["versions"].items()), "package drift")
    for stage in COUNTS:
        cross(read(P, stage))
        if stage != "refute":
            for n in (100000, 300000):
                cross(read(n, stage))
    for field in ("n", "count", "exit", "draw", "launch"):
        rows = records(P, "refute")
        bad = deepcopy(rows)
        if field == "n":
            bad[0]["n"] += 1
        elif field == "count":
            one(bad, "completed")["fits"] -= 1
        elif field == "exit":
            bad[-1]["code"] = 124
        elif field == "draw":
            one(bad, "refutation")["tests"][0]["estimates"].pop()
        else:
            one(bad, "law")["cat"]["iterations"] = 12
        try:
            validate(bad, P, "refute", rows)
        except ValueError:
            continue
        raise RuntimeError("mutation survived: "+field)
    require(not same_arms([.4, .8], [.8, .4]) and allowed(3000, 20*GIB)
            and not allowed(3200, 20*GIB) and not allowed(3000, 23*GIB),
            "arm or budget controls")
    return dict(controls="passed", pilot=P, pin=PIN, versions=env["versions"],
                drivers=FILES, stream_control=stream_control(), rejected_seeds=option_controls())


def main():
    cmd, *args = sys.argv[1:]
    if cmd == "controls":
        return controls()
    raw, stage = args
    if cmd == "pre":
        if raw == "auto":
            require(stage == "refute", "auto for refute only")
            require(not any(path(k, "refute", ext).exists() for k in (*NORMAL, 30000)
                            for ext in ("status", "time", "jsonl", "stderr")), "already attempted")
            return sampled_plan()
        require(int(raw) == 1_000_000, "earlier primary rungs closed")
        return plan(int(raw), stage)
    require(cmd == "post", "unknown action")
    r = read(int(raw), stage)
    r["arm_comparisons"] = cross(r)
    return r


if __name__ == "__main__":
    print(json.dumps(main(), allow_nan=False))
