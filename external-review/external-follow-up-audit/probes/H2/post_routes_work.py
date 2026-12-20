"""H2 pinned work descriptions. Scenarios never identify measured branches."""
import math
from statistics import median

import post_main_plan as plan
from post_main_plan import p, require


def draws(m, price, balance=True):
    cap = 30 * 10**12 if balance else 2_000_000_000
    wanted = max(2000, (800 if balance else 400) * m)
    allowed = cap // price if price else None
    if not price:
        # Calibration plans the default but no eligible rows trigger redraws.
        regime, selected = "zero_work", wanted
    elif allowed >= wanted:
        regime, selected = "full", wanted
    elif allowed >= 200 * m:
        regime, selected = "reduced", allowed
    else:
        regime, selected = ("normal_large" if balance else "chi_square_large"), None
    return dict(family=m, requested=wanted, allowed=allowed, selected=selected, regime=regime)


def balance_case(n, columns, m):
    width = 6 * (columns + 1)
    chunk = min(n, 8192, max(256, 2**20 // width))
    fixed = 9 * max(1, 2**28 // (72 * n)) * n + 8 * chunk * width
    batch = max(1, (2**28 - fixed) // (2*n + 9*chunk + 16*width))
    cost = n * (88 + 5866 * 2 + 68 * width) + (5685*n*width + batch-1) // batch
    return dict(n=n, width=width, batch=batch, ps=cost, **draws(m, cost))


def calibration(tested=None, slopes=None, work_rows=None):
    rule = dict(source="validation/_weight_calibration.py:1094-1102,2335-2364",
                tested=tested, slopes=slopes, work_rows=work_rows,
                assumptions="ordinary unclustered, default, eligible group work only")
    if None in (tested, slopes, work_rows):
        return dict(rule, regime="unresolved", family=None, requested=None, selected=None)
    if tested == 0 and work_rows == 0:
        return dict(rule, regime="omitted", family=slopes, requested=None, selected=None)
    return dict(rule, **draws(tested + slopes, work_rows, False))


# Names in the frozen assessment item records, in order.
DIAGNOSTICS = "support nuisance_models score_equations corrections truncation_curve refute learners".split()
SENSITIVITY = ("omitted_confounding robustness_value elements benchmark simulated_confounding "
               "contour evalue missingness tipping_gamma marginal_bounds").split()
GROUPS = {"diagnostics": [DIAGNOSTICS], "sensitivity": [SENSITIVITY],
          "assess": [DIAGNOSTICS, SENSITIVITY]}
TABLE = {"contour", "missingness", "truncation_curve", "marginal_bounds", "balance"}
OMITTED_SOLVE = ("sensitivity/omitted_variable.py:3684-3686,3951-3989 "
                 "omitted-variable robustness limit early return or Brent solve")
UNKNOWN = {
    "omitted": OMITTED_SOLVE,
    "omitted_confounding": OMITTED_SOLVE,
    "plot_sensitivity": "plotting/_sensitivity.py:188-217 selected grid and interval availability absent",
    "plot_confounding": "plotting/_evalue.py:250-273 EValue limit above one and curve count unknown",
    "nuisance_models": "tested members, omissions, slopes, work rows and calibration solves absent",
    "balance": "eligible comparisons and actual redraw reference absent",
    "robustness_value": "sensitivity/omitted_variable.py:_robustness_values early return or Brent solve",
    "missingness": "sensitivity/missingness.py:_targeted_tilt solving path absent",
    "tipping_gamma": "sensitivity/missingness.py:_first_crossing probes and refinement absent",
    "truncation_curve": "sensitivity/positivity.py:truncation_curve replay and targeting paths absent",
    "refute": "validation/refute.py:7010-7078 serial blocks, inner targeting paths absent",
    "benchmark": "omitted x1 replay, inner targeting path absent",
    "simulate": "2x2 perturbations, inner targeting paths absent",
}
NESTED = {"plot_balance": "balance", "plot_calibration": "nuisance_models",
          "plot_repeats": "repeat_spread"}
CALL = {"preview": "diagnostics.planned_refits", "diagnostics": "diagnostics.run_all",
        "sensitivity": "sensitivity.run_all", "balance": "sensitivity.covariate_balance",
        "simulate": "sensitivity.simulated_confounding", "omitted": "sensitivity.omitted_confounding",
        "benchmark": "sensitivity.benchmark", "refute": "diagnostics.refute",
        "fit": "CausalStudy.estimate", "plan": "CausalStudy.planned_fits", "assess": "assess"}
CALL.update({op: "diagnostics." + op for op in p.DIAG})
CALL.update({op: "sensitivity." + op for op in p.SENS})
CALL.update({op: "plotting." + op[5:] + " + Agg draw" for op in p.PLOTS})


def route(key, row):
    op = row["stage"]
    calls = [NESTED.get(op, op)]
    unavailable = []
    if op in GROUPS:
        reports = row["reports"]
        require([[r[0] for r in group] for group in reports] == GROUPS[op], "report membership")
        calls = []
        for group in reports:
            require(any(item[2] for item in group), "empty battery")
            for name, status, present in group:
                require(type(present) is bool and
                        ((present and status in {"completed", "passed", "warning", "failed"}) or
                         (not present and status in {"not_applicable", "deferred", "unavailable"})),
                        ("member status", name, status, present))
                if present:
                    calls.append(name)
                elif status == "unavailable":
                    unavailable.append(name)
    if op in p.PLOTS:
        require(row["returned"] == "Figure" and 0 < row["drawn"] <= row["axes"], "figure")
    if op in TABLE:
        require(row["rows"] > 0, "empty rows")
    if op == "tipping_gamma":
        x = row["crossing"]
        require((x is None and row["returned"] == "NoneType") or
                (x is not None and row["returned"] != "NoneType" and math.isfinite(x)), "crossing")
    if op == "simulate":
        require(row["cells"] == 4 and row["failures"] == 0, "grid")
    reasons = [UNKNOWN[x] for x in calls if x in UNKNOWN]
    reasons.extend(f"{x} unavailable, work before refusal unknown" for x in unavailable)
    if op == "fit":
        reasons.append("estimate targeting paths absent")
    if op == "assess" and "nuisance_models" not in calls:
        reasons.append("assessment eligibility requires review")
    solver = "analytic binary endpoints" if op == "marginal_bounds" else CALL[op]
    evidence = dict(stage=op, i=row["i"], source="probes/H2/post.py:inputs,operation,worker",
                    call=CALL[op], nested=calls, solver_or_policy=solver,
                    evidence="unresolved" if reasons else "inferred", reasons=reasons,
                    observed={k: row[k] for k in ("reports", "rows", "tests", "seed", "returned",
                              "axes", "drawn", "cells", "crossing", "refits", "actual", "calls",
                              "fits_by_refit", "estimates") if k in row})
    if "balance" in calls:
        evidence.update(source_rule="sensitivity/_balance_bands.py:draw_price,default_draws,batch_size",
                        conditional_only="two arms, all numeric columns eligible, ATE, default",
                        scenario=balance_case(key[3], key[4], key[4]),
                        actual_plan=dict(family=None, requested=None, selected=None))
    if "nuisance_models" in calls:
        evidence["actual_plan"] = calibration()
    if op in ("refute","preview"):
        evidence["nested"] = list(p.TESTS)
    if op in p.PREP:
        evidence["separate_preparation"] = p.PREP[op]
    if op in NESTED:
        evidence["nested_source"] = {"plot_balance":"plotting/_weights.py:613",
                                     "plot_calibration":"plotting/_diagnostics.py:226-235",
                                     "plot_repeats":"plotting/_diagnostics.py:repeats"}[op]
    return evidence


def signature(routes):
    reasons = sorted({reason for r in routes for reason in r["reasons"]})
    pieces = []
    for r in routes:
        obs = r["observed"]
        pieces.append(dict(policy=r["solver_or_policy"], members=r["nested"],
                           observed={k: v for k, v in obs.items() if k not in {"crossing"}}))
    if any(x != pieces[0] for x in pieces):
        reasons.append("repeats disagree")
    return dict(reasons=reasons, regime=None if reasons else pieces[0])


def distance(lo, hi, found):
    require(0 <= lo <= hi and found >= 0, "count range")
    endpoint = min(hi, max(lo, found))
    return dict(min=lo, max=hi, actual=found, agrees=endpoint == found,
                beyond_two=found > 2*endpoint or endpoint > 2*found)


def compare(record, found):
    return distance(record["max"] if record["exact"] else record["min"], record["max"], found)


def refutation(preview, row):
    require(preview["seed"] == row["seed"] == 402 and preview["expected_refits"] == 60
            and not preview["calls"] and not preview["refits"] and not row["failed"]
            and row["tests"] == [[t, 20, 0, True] for t in p.TESTS]
            and [x[:3] for x in preview["tests"]] == [[t, 20, 20] for t in p.TESTS]
            and len(row["fits_by_refit"]) == row["refits"] == 60, "serial order")
    blocks = {}
    for i, (test, _, _, lo, hi, bound) in enumerate(preview["tests"]):
        require(bound in ("upper", "exact"), "preview bound")
        count = sum(row["fits_by_refit"][20*i:20*i+20])
        blocks[test] = distance(hi if bound == "exact" else lo, hi, count)
    require(sum(x["actual"] for x in blocks.values()) == row["actual"] and
            all(x["agrees"] for x in blocks.values()), ("block fits", blocks))
    require(sum(x[3] for x in preview["tests"]) == preview["min"] and
            sum(x[4] for x in preview["tests"]) == preview["max"], "preview totals")
    return blocks


def components(rows):
    keys = ("wall", "learner", "overhead")
    peak = max(rows, key=lambda x: x["peak"])
    return dict(cold={k: rows[0][k] for k in keys},
                warm={k: median(r[k] for r in rows[1:]) for k in keys} if len(rows)>1 else None,
                peak=peak["peak"], peak_i=peak["i"], design_equiv=peak["design_equiv"],
                max_delta=max(r["delta"] for r in rows))


def inspect(key, env, rows, end):
    op, kind, level, n, width = key
    smoke = key in plan.pilot.SMOKE
    count = 1 if smoke else 4
    expected = p.configure(*key)
    require(all(env[k] == v for k, v in expected.items()) and env["repeats"] == count
            and env["seed"] == 402 and env["n_folds"] == 2 and env["n_jobs"] == 1
            and env["threads"] == p.h.THREADS and env["cat"] == (p.h.cat if level=="L1" else None)
            and env["available"] >= plan.floor_bytes(key), "fixture")
    layout = ["fit"] + ([p.PREP[op]] if op in p.PREP else []) + [op]
    order = [("plan", 0)] + [(stage, i) for i in range(count) for stage in layout]
    if kind == "raw":
        order = [("fit", 0)]
    require([(r["stage"], r["i"]) for r in rows] == order, "repeat order")
    alerts, routes = [], []
    for r in rows:
        stage = r["stage"]
        unit = 8 * max(n*plan.width(key), math.prod(r["largest"]))
        require(r["peak"] <= end["peak"] and r["delta"] == r["peak"] - r["base"] >= 0
                and r["design_bytes"] == unit and r["design_equiv"] == r["delta"]/unit
                and r["overhead"] == r["wall"] - r["learner"] >= 0 and r["wall"] > 0
                and (r["learner"] > 0) == (r["calls"] > 0)
                and all(type(v) is int and v > 0 for v in r["warnings"].values()), "measurement")
        require(r["actual"] == sum(x[3] for x in r["fits"]) <= r["calls"]
                and r["learner"] >= 0 and r["calls"] >= 0
                and all(x[3] > 0 for x in r["fits"]) and r["failed"] == 0
                and len(r["fits_by_refit"]) == r["refits"] == p.REFITS.get(stage, 0)
                and all(x > 0 for x in r["fits_by_refit"]), "stage counts")
        if stage in ("plan", "preview"):
            require(not r["calls"], "preview or plan called learner")
        if stage != "fit":
            require(r["actual"] == sum(r["fits_by_refit"]), "replay fits")
        elif kind != "raw":
            require(r["actual"] > 0 and r["width"] == plan.width(key), "required fit")
        if r["calls"] and not r["actual"]:
            alerts.append([stage, r["i"], "prediction_only_review"])
        if r["design_equiv"] > 8:
            alerts.append([stage, r["i"], "above_eight_design_units"])
        if kind != "raw":
            require(r["status"] == "completed" and r["returned"] and
                    (stage == "tipping_gamma" or r["returned"] != "NoneType"), "result")
            evidence = route(key, r)
            if stage in ("plot_sensitivity", "plot_confounding"):
                prepared = routes[-1]
                require(prepared["stage"] == p.PREP[stage] and prepared["i"] == r["i"],
                        "unpaired drawing input")
                # Include the upstream payload in the signature, without adding its time.
                evidence["observed"]["prepared"] = prepared["observed"]
                evidence["reasons"].extend("input: " + why for why in prepared["reasons"])
            routes.append(evidence)
    result = dict(environment=env, observed=rows, elapsed=end["elapsed"], peak=end["peak"],
                  routes=routes, alerts=alerts)
    if kind == "raw":
        require(end["status"] == "expected_refusal" and not rows[0]["calls"], "raw refusal")
        return result
    stages = {s: components([r for r in rows if r["stage"] == s]) for s in layout}
    checks, paired, blocks = [], [], []
    for i in range(count):
        batch = rows[1+i*len(layout):1+(i+1)*len(layout)]
        fit, tool = batch[0], batch[-1]
        check = dict(fit=compare(rows[0], fit["actual"]))
        if op == "refute":
            preview = batch[1]
            blocks.append(refutation(preview, tool))
            check.update(models=compare(preview, tool["actual"]), refits=distance(60,60,tool["refits"]))
        checks.append(check)
        per = tool["wall"]/max(1, tool["refits"])
        ratio = per/fit["wall"]
        paired.append(dict(i=i, wall_per_call_or_refit=per, ratio=ratio, above_one=ratio>1))
        if ratio > 1:
            alerts.append([op, i, "above_fit_wall"])
    ratios = [x["ratio"] for x in paired]
    warm = None if smoke else median(ratios[1:])
    flags = [{k: {a: v[a] for a in ("agrees", "beyond_two")} for k,v in c.items()} for c in checks]
    require(end["stages"] == stages and end["checks"] == flags and end["paired_ratios"] == ratios
            and end["warm_ratio"] == warm and all(x["agrees"] for c in checks for x in c.values()),
            "independent summary")
    work = signature([x for x in routes if x["stage"] == op])
    if any(alert[0]==op and alert[2]=="prediction_only_review" for alert in alerts):
        work["regime"] = None
        work["reasons"].append("prediction-only access requires review")
    prep = signature([x for x in routes if x["stage"] == p.PREP[op]]) if op in p.PREP else None
    unpriced = sorted(set(work["reasons"] + (prep["reasons"] if prep else [])))
    return dict(result, stages=stages, paired=paired, warm_ratio=warm, checks=checks,
                serial_block_model_fits=blocks, operation=work, preparation=prep,
                unpriced_reasons=unpriced, scheduling_flag=plan.route(key),
                review_price=bool(unpriced and plan.route(key) == "pilot_fixture"),
                outcome=("two-time survival" if env["family"]=="surv" else
                         "binary" if op in {"simulate","missingness","tipping_gamma","marginal_bounds"}
                         else "bounded continuous"))
