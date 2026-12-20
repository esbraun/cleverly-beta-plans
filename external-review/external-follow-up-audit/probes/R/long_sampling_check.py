"""Read deposited pilot records only. No fits, draws, empirical performance or sampler tests."""
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re


PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
PILOT = "9a2998a7e749f1e996e971a58821367f5ae463e3"
P = Path("runs/R-long-sampling")
KEYS = ("blip[A1:1:intercept]", "blip[A2:1:A1]", "blip[A2:1:intercept]", "ate_regimen[a vs n]")
CASES = ("weak", "tail", "milder", "dense", "5", "6")
GRID = (
    ("always", 2000, ("auto", "old"), 2000),
    ("never", 2000, ("auto", "old"), 2000),
    ("a1", 2000, ("auto", "old"), 2000),
    ("a1", 8000, ("auto", "old", "explicit"), 3000),
    ("rare", 8000, ("auto", "old"), 2000),
    ("a1", 32000, ("auto", "old", "small"), 4000),
    ("a1", 128000, ("auto", "old"), 3200),
)
TRUNC = "truncated_cumulative_plugin"
issues = []


def emit(kind, **fields):
    print(json.dumps({"kind": kind, **fields}, sort_keys=True, allow_nan=False), flush=True)


def check(ok, *context):
    if not ok:
        issues.append(context)


def unique(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("duplicate JSON key")
    return result


def finite(x):
    if isinstance(x, dict):
        return all(map(finite, x.values()))
    if isinstance(x, list):
        return all(map(finite, x))
    return not isinstance(x, float) or math.isfinite(x)


def manifest():
    for j, case in enumerate(CASES):
        for i in range(8):
            yield ("X165", case, 2000, 8165000+100*j+i, 9165000+100*j+i)
    for j, (law, n, arms, _) in enumerate(GRID):
        for i in range(2):
            for method in ("LTMLE", "SDR"):
                for folds in (1, 5):
                    for arm in arms:
                        yield ("X164", law, n, 8164000+100*j+i, method, folds, arm)


def key(r):
    if r["row"] == "X165":
        return (r["row"], r["case"], r["n"], r["seed"], r["fit_seed"])
    return (r["row"], r["law"], r["n"], r["seed"], r["method"], r["folds"], r["arm"])


def load():
    env = Path("runs/wave-long-sampling-pilot.txt").read_text().splitlines()
    assert env[0].split() == [PIN, PILOT]
    assert env[3] == "8" and any(s.startswith("3.13.") for s in env)
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                 "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "POLARS_MAX_THREADS"):
        assert name+" 1" in env
    assert (P/"pilot.status").read_text().strip() == "0"
    assert not (P/"pilot.stderr").read_bytes()
    timing = (P/"pilot.time").read_text()
    assert "probes/R/long_sampling.py pilot" in timing and "Exit status: 0" in timing
    peak = int(re.search(r"Maximum resident set size \(kbytes\): (\d+)", timing)[1])
    elapsed = next(s.split("): ")[1] for s in timing.splitlines() if "Elapsed (wall clock)" in s)
    wall = sum(60**i*float(v) for i,v in enumerate(reversed(elapsed.split(":"))))
    truth, *rows, end = [json.loads(line, object_pairs_hook=unique)
                         for line in (P/"pilot.jsonl").read_text().splitlines()]
    assert truth["kind"] == "truth" and end["kind"] == "complete" and end["attempts"] == 176
    assert all(r["kind"] == "attempt" for r in rows)
    assert list(map(key, rows)) == list(manifest()) and len(set(map(key, rows))) == 176
    assert finite([truth, rows, end])
    assert all(r["seconds"] > 0 and 0 < r["rss_kib"] <= peak for r in rows)
    assert all(a["rss_kib"] <= b["rss_kib"] for a,b in zip(rows, rows[1:]))
    spent = sum(r["seconds"] for r in rows)
    assert 0 < spent <= end["seconds"] <= wall + .01 and wall < 1080
    emit("deposits", library=PIN, pilot=PILOT, x165=48, x164=128, wall_s=wall,
         driver_s=end["seconds"], attempt_s=spent, nonattempt_s=wall-spent,
         gnu_peak_kib=peak, driver_peak_kib=max(r["rss_kib"] for r in rows),
         external_checks=["wrapper finish marker", "archive SHA256 receipts"])
    return truth, rows, peak


def verify_truth(t):
    y = t["x164"]
    assert abs(y["always"] - y["never"] - y["contrast"]) < 1e-11
    gaps = [abs(y[name]-v) for name, v in zip(("never", "always"), t["via_recursion"], strict=True)]
    lag_gap = abs(t["no_lag"]-y["never"])
    assert max(gaps) < 1e-11 and lag_gap > .01
    assert set(t["x165"]) == set(KEYS)
    for k,v in zip(KEYS, (2., .7, .5, 3.2)):
        assert abs(t["x165"][k]-v) < 1e-13
    assert 0 < t["rare"] < 1 and abs(t["rare"]-t["rare_check"]) < 1e-14
    def mass(p):
        def term(k):
            return math.comb(2000,k)*p**k*(1-p)**(2000-k)
        return 1-math.fsum(term(k) for k in range(6)), term(6)
    tail, six = mass(t["rare"])
    assert abs(tail-mass(t["rare_check"])[0]) < 1e-12
    assert abs(tail-t["prob_eligible_upper"]) < 1e-12
    assert abs(six / t["prob_eligible_upper"] - t["conditional_k6"]) < 1e-11
    emit("truth", max_mean_gap=max(gaps), deleted_lag_gap=lag_gap, p=t["rare"],
         independent_tail=tail, binomial_gap=abs(tail-t["prob_eligible_upper"]),
         conditional_k6=t["conditional_k6"], sn_contrasts="checked",
         distribution_check="reserved for main")


labels = defaultdict(Counter)
reasons = defaultdict(Counter)
warnings = defaultdict(Counter)
flows = defaultdict(Counter)
gates = Counter()
durations = defaultdict(list)
control = {}
by_seed = {}


def inspect(r, names, route, flow):
    estimates = r["estimates"]
    assert set(estimates) == set(names), key(r)
    for name, e in estimates.items():
        se, low, high = e["plugin"]
        check(se > 0 and low < high and e["variance_rel_sd"] >= 0, "diagnostic", key(r), name)
        assert type(e["issued"]) is bool
        expected_status = "influence_curve" if e["issued"] else TRUNC
        check(e["status"] == expected_status, "status", key(r), name, e["status"])
        scale = "skew_t" if r["row"] == "X165" else ("mover" if name == "contrast" else "range_logit")
        check(e["scale"] == scale, "scale", key(r), name, e["scale"])
        assert e["label"] in {"supported", "experimental"} and e["reason"].strip()
        if e["label"] == "supported":
            check(bool(e["row"]) and e["row"] in e["reason"], "support", key(r), name)
        state = e["label"] + (" issued" if e["issued"] else " withheld")
        labels[route][state] += 1
        reasons[route][e["reason"]] += 1
        flows[flow][name+" "+state] += 1


def snmm(r):
    case = r["case"]
    counts = r["counts"]
    k = r["k"]
    assert len(counts) == 4 and min(counts) >= 0 and sum(counts) == 2000 and k == counts[2]
    if case in ("5","6"):
        assert k == int(case)
    if case == "tail":
        assert k >= 6
    pairs = [counts[:2], counts[2:], [sum(counts[:2]), sum(counts[2:])]]
    info = min(a*b/(a+b) if a+b else 0 for a,b in pairs)
    assert abs(info-r["information"]) < 1e-12
    if info < 5:
        msg = r.get("message", "")
        check("estimates" not in r and r.get("refusal") == "DataError" and "node 2 (A2)" in msg
              and "A1" in msg and ("not identified" if not k else "too weakly identified") in msg,
              "refusal", key(r), msg)
        flows[case]["missing level" if not k else "weak cell"] += 1
        if case == "5" and min(counts) >= 5:
            gates["K5 naive minimum would admit"] += 1
        return
    if "refusal" in r:
        check(False, "above-floor refusal", key(r), r["message"])
        return
    inspect(r, KEYS, "SNMM", case)
    if all(e["issued"] for e in r["estimates"].values()):
        gates[case+" issued"] += 1
    else:
        check(False, "SNMM withholding", key(r))


def longitudinal(r):
    ident = key(r)
    _, law, n, seed, method, folds, arm = ident
    route = f"{method}/{folds}"
    flow = f"{law}/{n}/{arm}"
    if "refusal" in r:
        check(False, "unexpected refusal", ident, r["message"])
        return
    levels = [law] if law in ("always", "never") else ["always", "never"]
    names = levels if len(levels) == 1 else levels+["contrast"]
    inspect(r, names, route, flow)
    rate = min(.01, 5/(math.sqrt(n)*math.log(n)))
    lower = {"auto":rate, "old":.01, "small":1e-6, "explicit":rate}[arm]
    assert abs(r["resolved"][0]-lower) < 1e-15 and r["resolved"][1] == 1
    clips = r["clipping"]
    assert set(clips) == set(levels) == set(r["followers"])
    assert by_seed.setdefault(seed, r["followers"]) == r["followers"]
    for name, c in clips.items():
        f = r["followers"][name]
        assert 0 < f["n"] <= n and 0 <= f["below01"] <= 1 and f["max_weight"] >= 1
        assert 0 <= c["max_share"] <= 1 and 0 < c["min_raw"] <= 1
        check(abs(c["min_bounded"] - max(lower, c["min_raw"])) < 1e-14,
              "resolved prefix", ident, name)
        if arm == "small":
            check(c["max_share"] == 0 and c["min_raw"] >= lower, "small clips", ident, name)
            gates["small prefix checks"] += 1
    if len(levels) == 1:
        gates["dense "+law] += 1
    expected = {}
    for name in names:
        e = r["estimates"][name]
        reads = levels if name == "contrast" else [name]
        t1 = any(clips[v]["max_share"] > .05 for v in reads)
        t2 = (arm == "auto" and any(clips[v]["min_bounded"] < .01 for v in reads)
              and e["variance_rel_sd"] > .125)
        inherited = name == "contrast" and any(expected[v] for v in levels)
        expected[name] = t1 or t2 or inherited
        check(e["issued"] != expected[name], "flag", ident, name, t1, t2, inherited)
        trigger = "T1" if t1 else "T2" if t2 else "inherited" if inherited else "unflagged"
        gates[trigger] += 1
        if not e["issued"]:
            gates["diagnostic counted as issued mutation"] += 1
            check("PositivityWarning" in r["warnings"], "withholding warning", ident, name)
        pair = (seed, method, folds, name)
        if arm == "auto":
            control[pair] = (e, trigger)
        elif n == 2000 or arm == "explicit":
            ref, why = control[pair]
            check((e["psi"], e["plugin"]) == (ref["psi"], ref["plugin"]), "numeric twin", ident, name)
            gates["2k identities" if n == 2000 else "8k identities"] += 1
            if n == 2000:
                check(e["issued"] == ref["issued"], "2k issuance", ident, name)
            elif why == "T2" and not ref["issued"] and e["issued"]:
                gates["T2-only issuance change"] += 1
                if name != "contrast":
                    gates["T2-only level change"] += 1


def budget(peak):
    fresh = historical = 0.
    for law,n,arms,reps in GRID:
        maxima = {}
        for method in ("LTMLE","SDR"):
            for folds in (1,5):
                for arm in arms:
                    times = durations[(law,n,method,folds,arm)]
                    assert len(times) == 2
                    maxima[f"{method}/{folds}/{arm}"] = max(times)
        planned = 1.5 * sum(maxima.values())
        main = reps*planned
        old = 800*planned if n == 32000 else 0.
        emit("capacity", law=law, n=n, seconds_max=maxima, main_worker_s=main,
             historical_worker_s=old, full_confirmation_worker_s=4*main)
        fresh += main
        historical += old
    snmax = {case:max(durations[(case,)]) for case in CASES}
    # Reserve the slower eligible path too, even for ordinary weak histories.
    snold = 200*1.5*max(snmax.values())
    snmain = 1.5*(4000*(snmax["tail"]+snmax["milder"]) + 2000*snmax["dense"])
    emit("capacity", law="SNMM", n=2000, seconds_max=snmax, main_worker_s=snmain,
         historical_worker_s=snold, full_confirmation_worker_s=4*snmain)
    emit("compute_only", main_worker_h=(fresh+snmain)/3600,
         historical_worker_h=(historical+snold)/3600,
         ideal_7way_h=(fresh+snmain+historical+snold)/25200,
         seven_process_reserve_gib=1.5*7*peak/2**20,
         excludes=["startup", "upload", "concurrent throughput adjustment", "supervisor", "OS"])


def main():
    if not __debug__:
        raise SystemExit(64)
    t, rows, peak = load()
    verify_truth(t)
    for r in rows:
        route = r.get("case") or f'{r["method"]}/{r["folds"]}'
        assert set(r["warnings"]) == set(r["messages"])
        for name, count in r["warnings"].items():
            assert type(count) is int and count > 0 and r["messages"][name].strip()
            warnings[route][name] += count
        if r["row"] == "X165":
            durations[(route,)].append(r["seconds"])
            snmm(r)
        else:
            durations[tuple(r[k] for k in ("law", "n", "method", "folds", "arm"))].append(r["seconds"])
            longitudinal(r)
    for k in ("T1", "unflagged", "T2-only level change", "diagnostic counted as issued mutation",
              "tail issued", "6 issued", "milder issued", "dense issued"):
        check(gates[k] > 0, "missing witness", k)
    for k,count in {"K5 naive minimum would admit":8, "small prefix checks":16,
                    "dense always":16, "dense never":16, "2k identities":40, "8k identities":24}.items():
        check(gates[k] == count, k, gates[k], count)
    rare = [by_seed[s]["never"]["max_weight"] for s in (8164400,8164401)]
    check(max(rare) > 1000, "rare witness")
    emit("controls", counts=gates, rare_weights=rare)
    emit("parameter_records", states=labels, reasons=reasons, warning_events=warnings)
    for group, counts in flows.items():
        emit("flow", group=group, counts=counts)
    budget(peak)
    emit("complete", issues=issues, attempts=len(rows), eligible_for_main_release=False,
         policy="No coverage below 500 per denominator. Only supported issued intervals enter alarms.")
    if issues:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
