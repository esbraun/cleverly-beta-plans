"""X158-F6 no-fit audit. Read only completed, sealed deposits on the isolated worker."""
from collections import Counter
import gzip
from hashlib import sha256
from importlib.metadata import version
from itertools import product
import json
import math
import os
from pathlib import Path
import platform
import re
from statistics import median
import subprocess
import sys

import numpy as np
from scipy.special import roots_legendre
from scipy.stats import beta

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
WORKER = "9cd9868c5b4e270359dd25323c74a84317434d9c"
MAIN = "46af038537f69f09244401b41b08fb5cf72a218d"
BRIEF = Path("briefs/R-dose-recount.md")
MAIN_JOB = "rmain-dose-main-a"
SEEDS = {"main": {"a2": 20000, "a4": 40000, "contrast": 60000, "milder": 8170000},
         "confirm": {"a2": 8200000, "a4": 8220000, "contrast": 8240000}}
CONFIRM = {"a2": [5], "a4": [5], "contrast": [7, 12]}
HIGH = "The registered dose-response study measures this configuration (scenario binary, tail)."
LOW = ("The effective number of rows behind this dose-response point is below the declared "
       "floor, where no registered study measures the interval. X95 in docs/roadmap.md "
       "holds the measurements.")
THREADS = {k: "1" for k in ("BLIS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
                             "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "POLARS_MAX_THREADS")}
PACKAGES = {"cleverly": "0.2.11", "joblib": "1.6.0", "numpy": "2.5.4", "pandas": "3.1.1",
            "pyarrow": "26.0.1", "scikit-learn": "1.9.1", "scipy": "1.18.1",
            "threadpoolctl": "3.8.0"}
STAMP = dict(schema=1, plans=WORKER, library=PIN, threads=THREADS, workers=7,
             python="3.13.18", packages=PACKAGES, arch="x86_64")


def need(ok, where):
    if not ok:
        raise ValueError(str(where))


def encode(x):
    return json.dumps(x, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def emit(event, **fields):
    print(encode(dict(event=event, **fields)).decode(), flush=True)


def git(*args):
    return subprocess.check_output(["git", *args], text=True, timeout=120).strip()


def contents(path):
    need(path.is_file() and not path.is_symlink(), path)
    return path.read_bytes()


def base(stage):
    return Path("runs/R-dose-" + stage)


def job(stage, cell):
    return MAIN_JOB if stage == "main" else "rmain-dose-confirm-" + cell + "-a"


def wave(name):
    return Path("runs/wave-" + name + ".txt")


def authenticate():
    rev = git("rev-parse", "HEAD")
    need(sys.argv[1:] == [rev] and sys.flags.isolated and __debug__
         and Path.cwd().resolve() == Path(__file__).resolve().parents[2], "invocation")
    need(platform.python_version() == STAMP["python"] and platform.machine() == STAMP["arch"]
         and all(os.environ[k] == v for k, v in THREADS.items())
         and all(version(k) == v for k, v in PACKAGES.items()), "runtime")
    sources = {}
    for p in (BRIEF, Path("probes/R/dose_recount.py"), Path("briefs/short.sh")):
        oid = git("rev-parse", "HEAD:./" + str(p))
        need(oid == git("hash-object", "--no-filters", str(p)), p)
        sources[str(p)] = oid
    # Only a later reviewed brief containing all three independent pins may unlock intake.
    rows = [s.split() for s in contents(BRIEF).decode().splitlines() if s.startswith("seal ")]
    need([r[1] for r in rows] == list(CONFIRM) and all(len(r) == 6 for r in rows), "seal rows")
    pins = {base("main"): "bf2577c0bb2644c80ff6397dec58fc56b44b9247",
            wave(MAIN_JOB): "fa2fd43e06d3e302a49e18e6854ec1cf167c4388"}
    deposits = {"main": MAIN}
    for _, cell, deposit, data, logs, env in rows:
        need(all(re.fullmatch("[0-9a-f]{40}", s) for s in (deposit, data, logs, env)),
             ("hold for completed deposit", cell))
        name = job("confirm", cell)
        deposits[cell] = deposit
        pins[base("confirm")/"main"/cell] = data
        pins[base("confirm")/"logs"/name] = logs
        pins[wave(name)] = env
    for p, oid in pins.items():
        need(git("rev-parse", "HEAD:./" + str(p)) == oid, p)
    for stage, cells in SEEDS.items():
        root = base(stage)
        need(not root.is_symlink() and {p.name for p in root.iterdir()} == {"main", "logs"}
             and not any(p.is_symlink() or p.name.startswith(".pending-") for p in root.rglob("*"))
             and {p.name for p in (root/"main").iterdir()} == set(cells)
             and {p.name for p in (root/"logs").iterdir()} == {job(stage, c) for c in cells},
             (stage, "inventory"))
    # Committed identities above plus the corresponding tracked working bytes.
    git("diff", "--no-ext-diff", "--quiet", "HEAD", "--", *(str(p) for p in pins))
    for name in [MAIN_JOB, *(job("confirm", c) for c in CONFIRM), "dose-recount"]:
        env = contents(wave(name)).decode().splitlines()
        need(env[0].split() == [PIN, rev if name == "dose-recount" else WORKER]
             and env[1] == "Linux x86_64" and env[7].split()[0] == STAMP["python"]
             and all(k+" "+v in env for k, v in THREADS.items())
             and all(k+" "+PACKAGES[k] in env for k in
                     ("cleverly", "numpy", "scipy", "pandas", "scikit-learn")), name)
    emit("manifest", plans=rev, deposits=deposits, stamp=STAMP, blobs=sources,
         pins={str(k): v for k, v in pins.items()}, fits=0, draws=0)


def grid(cell):
    if cell == "contrast":
        return list(product((.4, .5, 1.), (.1, .25, .5, 4.5, 4.75, 4.9)))
    return list(product((.8, 1.2), (2.5, 3.5, 4., 4.25)))


def intercept(cell, h, d, order):
    # Independent normal equations in dose units, normal index integrated on [-10,10].
    u, w = roots_legendre(order)
    lower, upper = (0., 5.) if cell == "contrast" else (.5, 4.5)
    lo, hi = max(lower, d-h), min(upper, d+h)
    a = (lo+hi)/2 + (hi-lo)/2*u
    x = 10*u
    prob = 10*w*np.exp(-.5*x*x)/math.sqrt(2*math.pi)
    need(abs(prob.sum()-1) < 1e-12, "normal mass")
    A = a[:, None]
    if cell == "contrast":
        eta = -.3 + .9*np.sin(1.1*(A-1.5)) + (.8+.1*A)*math.sqrt(.74)*x
        y = (1/(1+np.exp(-eta))) @ prob
    else:
        eta = -.5 + .6*np.sin(A) + .5*x
        y = (.6/(1+np.exp(-eta)) + .4/(1+np.exp(.4-eta))) @ prob
    design = np.column_stack((np.ones(order), a-d))
    weighted = design.T * (w * (1-((a-d)/h)**2))
    return float(np.linalg.solve(weighted @ design, weighted @ y)[0])


def command(folder, key, stage, cell, start, end, selected, truth, expected):
    suffix = ".jsonl" if key == "summary" else ".log"
    prefix = folder/(cell+"-"+key)
    expected.update(prefix.name+s for s in (".status", ".stderr", suffix))
    need(contents(prefix.with_suffix(".status")) == b"0\n"
         and not contents(prefix.with_suffix(".stderr")), prefix)
    payload = contents(prefix.with_suffix(suffix))
    records = [json.loads(s) for s in payload.splitlines()]
    need(payload == b"".join(encode(r)+b"\n" for r in records), prefix)
    first, *body, last = records
    labels = dict(stage=stage, cell=cell, start=start, end=end)
    need(encode(first) == encode(dict(event="start", stamp=STAMP, targets=selected,
                                       truth=truth, **labels))
         and encode(last) == encode(dict(event="complete", **labels)), prefix)
    if key == "summary":
        return body, sha256(payload).hexdigest()
    need(sorted(r["chunk"] for r in body) == list(range(start, end)), prefix)
    verify = key.endswith("-verify")
    for r in body:
        item = dict(cell=cell, stage=stage, event="verified" if verify else "published",
                    chunk=r["chunk"], sha256=r["sha256"])
        if not verify:
            need(r["seconds"] > 0, prefix)
            item.update(errors=0, problems=0, seconds=r["seconds"])
        need(encode(item) == encode(r) and type(r["chunk"]) is int, (prefix, r["chunk"]))
    return {r["chunk"]: r["sha256"] for r in body}


def inspect(row, cell, index, seed, pairs):
    loc = cell, index
    need(set(row) == {"i", "seed", "fitseed", "warnings", "state", "rows", "qdiff",
                      "density_error", "wrong_density_in_band"}
         and row["state"] == "fit" and row["i"] == index and row["seed"] == row["fitseed"] == seed
         and all(type(row[k]) is int for k in ("i","seed","fitseed"))
         and 0 <= row["qdiff"] <= 1e-10 and 0 <= row["wrong_density_in_band"] <= 1
         and row["density_error"] >= 0 and len(row["rows"]) == len(pairs), loc)
    lows = []
    numbers = "h d psi se os os_se noR flip no_density retarget kish_error kish window window_check capped".split()
    for j, ((h, d), p) in enumerate(zip(pairs, row["rows"], strict=True)):
        lo, hi = p["ci"]
        need(set(p) == set(numbers) | {"ci","label","reason","issued","inference","below"}
             and all(type(x) in (int, float) and math.isfinite(x)
                     for x in [lo, hi, *(p[k] for k in numbers)])
             and (p["h"], p["d"]) == (h, d) and p["issued"] is True
             and lo <= p["psi"] <= hi and lo < hi and min(p["se"],p["os_se"],p["kish"]) > 0
             and all(type(p[k]) is int for k in ("window", "window_check", "capped"))
             and p["window"] == p["window_check"] and 0 < p["window"] <= (4000 if cell == "a4" else 2000)
             and 0 <= p["capped"] <= p["window"] and 0 <= p["retarget"] <= 1e-10
             and 0 <= p["kish_error"] <= 1e-9 and p["no_density"] >= 0, (loc, j))
        low = min(p["window"], p["kish"]) < 60
        if low:
            lows.append(j)
        status = (("experimental", "low_dose_support_plugin", LOW) if low else
                  ("supported", "influence_curve", HIGH))
        need(p["below"] is low and (p["label"],p["inference"],p["reason"]) == status, (loc, j))
    msg = (f"DataWarning: {len(lows)} pair(s) have a node Kish effective size, or a window row count, "
           "below 60; their intervals are labelled low_dose_support_plugin")
    need(row["warnings"] == ([msg] if lows else [])
         and any(p["no_density"] > 1e-10 for p in row["rows"]), loc)
    return tuple(lows)



def compare(actual, saved, key):
    if isinstance(actual, dict):
        need(isinstance(saved, dict) and actual.keys() == saved.keys(), key)
        for k, v in actual.items():
            compare(v, saved[k], key+"/"+k)
    elif isinstance(actual, float):
        need(type(saved) is float and math.isclose(actual, saved, abs_tol=1e-12, rel_tol=1e-11),
             (key, actual, saved))
    else:
        need(type(actual) is type(saved) and actual == saved, (key, actual, saved))


def prop(k, n):
    need(0 <= k <= n, (k,n))
    if not n:
        return dict(hits=0, m=0, p=None, lo=None, hi=None, mcse=None)
    return dict(hits=k, m=n, p=k/n, mcse=math.sqrt(k*(n-k)/n**3),
                lo=float(beta.ppf(.005, k, n-k+1)) if k else 0.,
                hi=1.-float(beta.ppf(.005, n-k, k+1)) if k < n else 1.)


def stats(values):
    n = len(values)
    avg = math.fsum(values)/n if n else None
    err = (math.sqrt(math.fsum((v-avg)**2 for v in values)/(n*(n-1))) if n > 1 else None)
    return dict(mean=avg, mcse=err)


def sign(values, low):
    x = sorted(values)
    n = len(x)
    # First j with P(Bin(n,.5) <= j) >= 1/200.
    j, term, total = 0, 1, 1
    while 200*total < 1 << n:
        j += 1
        term = term*(n-j+1)//j
        total += term
    need(j > 0, "median rank")
    a, b = x[j-1], x[n-j]
    return dict(median=median(x), lo=a, hi=b, fraction_lt=prop(sum(v < .1 for v in x), n),
                resolved=b < .1 if low else a >= .1)


def instruments(records, cell):
    n = len(records)
    gates = {"density": sign([r["density_error"] for r in records], True)}
    if cell == "a2":
        interior = [r["rows"][0] for r in records]
        for k in ("os", "noR", "flip"):
            gates[k] = sign([abs(p[k]-p["psi"])/p["os_se"] for p in interior], k == "os")
    mut = prop(sum(r["wrong_density_in_band"] < .5 for r in records), n)
    need(all(g["resolved"] for g in gates.values()) and mut["lo"] > .5,
         ("unresolved instrument", cell, gates, mut))
    return dict(gates=gates, density_mutation=mut, validity_holds=[])


def boundary(k, n, a, b):
    # Sign of F_(a/b)(k) - .005. Subtract the upper tail from one, in integers.
    # For k < n this is the sign of U(k,n) - a/b. U(n,n) = 1.
    term = a**n
    total = 0
    for i in range(n, k, -1):
        total += term
        term, remainder = divmod(term*i*(b-a), (n-i+1)*a)
        need(remainder == 0, "integer binomial recurrence")
    return 199*b**n - 200*total


def screen(k, short, n, stage, primary):
    need(short <= k, "nested controls")
    out = dict(coverage=prop(k,n), shortened=prop(short,n),
               decision="descriptive", request_4R=False)
    if not primary:
        return out
    if n < 500:
        out["decision"] = "insufficient"
        return out
    direct = boundary(k,n,237,250) < 0
    near = 20*k < 19*n and not direct and boundary(k,n,119,125) <= 0
    control = 20*(k-short) >= n and boundary(short,n,237,250) < 0
    u = out["coverage"]["hi"]
    need(direct == (u < .948) and near == (k/n < .95 and .948 <= u <= .952)
         and control == (20*(k-short) >= n and out["shortened"]["hi"] < .948),
         ("endpoint gate disagreement", k, n))
    trigger = stage == "main" and near
    out.update(near=near, control_pass=control, request_4R=trigger)
    if trigger:
        out["decision"] = "pending_4R"
    elif not control:
        out["decision"] = "inconclusive_control"
    elif near:
        out["decision"] = "inconclusive_confirmation"
    else:
        out["decision"] = "clear_alarm" if direct else "no_alarm"
    return out


def tally(group, truth, R, stage, primary, a1):
    eligible = [x for x in group if x["issued"]]
    m = len(eligible)
    above = below = short = os_hits = 0
    gaps, errors = [], []
    for p in eligible:
        l, u = p["ci"]
        above += u < truth
        below += l > truth
        hit = l <= truth <= u
        short += (3*p["psi"]+l)/4 <= truth <= (3*p["psi"]+u)/4
        other = abs(p["os"]-truth) <= 1.96*p["os_se"]
        os_hits += other
        gaps.append(other-hit)
        errors.append(p["psi"]-truth)
    k = m-above-below
    result = screen(k,short,m,stage,primary)
    bias = stats(errors)
    if primary and m >= 500 and bias["mcse"] > 0:
        threshold = 3.5*bias["mcse"]
        sd = math.sqrt(m)*bias["mcse"]
        shifted = abs(math.fsum(v+2*sd for v in errors)/m) > threshold
        bias.update(shifted_control=shifted, flag=abs(bias["mean"]) > threshold if shifted else None)
    if a1:
        result["A1"] = ("insufficient" if m < 3000 else "below_92" if 100*k < 92*m else
                        "below_93" if 100*k < 93*m else "at_least_93")
    return dict(**result, label_frequency=prop(len(group),R), issued=prop(m,R),
                yield_all=prop(k,R), withheld=len(group)-m, truth_above=prop(above,m),
                truth_below=prop(below,m), one_step=prop(os_hits,m), paired_gap=stats(gaps), bias=bias)


def reconcile(stage, cell, records, summary, selected, truth, warnings, audit):
    R = len(records)
    key = stage+"/"+cell
    def event(kind, **fields):
        return dict(stage=stage, cell=cell, event=kind, **fields)
    need(len(summary) == 3+4*len(truth), key)
    compare(event("review", n=0, first=[]), summary[0], key)
    compare(event("attempts", R=R, examples=[], warned=prop(R-warnings[()],R),
                  states={k: prop(R if k == "fit" else 0,R) for k in ("fit","refused","error")}),
            summary[1], key)
    gates = instruments(records,cell)
    compare(event("instruments", **gates), summary[2], key)
    emit("cell", stage=stage, cell=cell, attempts=R, instruments=gates,
         warnings_by_low_indices=[[list(w), n] for w,n in sorted(warnings.items())], **audit)
    triggers = []
    for j, (h,d,t) in enumerate(truth):
        where = f"{key}/{j}"
        meta = dict(index=j,h=h,d=d)
        points = [r["rows"][j] for r in records]
        pos = 3+4*j
        support = dict(truth=t, statuses=dict(Counter(p["inference"] for p in points)),
                       reasons=dict(Counter(p["reason"] for p in points)),
                       below=prop(sum(p["below"] for p in points),R),
                       window_alone=prop(sum(p["window"] < 60 <= p["kish"] for p in points),R),
                       capped=prop(sum(p["capped"] > 0 for p in points),R))
        compare(event("support", **meta, **support), summary[pos], where)
        for off, label in enumerate(("all", "supported", "experimental"), 1):
            saved = summary[pos+off]
            primary = j in selected and label == "supported"
            fixed = event("pair", **meta, label=label, primary=primary,
                          screen_only=True, validity_holds=[])
            if stage == "confirm" and not primary:
                # Integrity only. Do not recount outcomes of any unreleased confirmation row.
                need(all(encode(saved[k]) == encode(v) for k,v in fixed.items())
                     and saved["decision"] == "descriptive" and saved["request_4R"] is False, where)
                continue
            group = [p for p in points if label == "all" or p["label"] == label]
            result = tally(group,t,R,stage,primary,
                           primary and stage == "main" and cell in ("a2","a4"))
            compare(dict(**fixed, **result), saved, where+"/"+label)
            if not primary:
                continue
            if result["request_4R"]:
                triggers.append(j)
            kish = [p["kish"] for p in group if p["issued"]]
            eligible_caps = sum(p["capped"] > 0 for p in group if p["issued"])
            emit("primary", stage=stage, cell=cell, **meta, truth=t, **result,
                 capped_all=support["capped"], capped_eligible=prop(eligible_caps,len(kish)),
                 window_alone=support["window_alone"], below=support["below"],
                 kish_eligible=[min(kish),median(kish),max(kish)] if kish else None,
                 eligible_kish_60_to_under_80=sum(60 <= v < 80 for v in kish))
            if stage == "main" and cell == "contrast" and j == 10:
                need(warnings == Counter({(0,5,6,11):4000}) and not eligible_caps
                     and (len(kish),result["coverage"]["hits"],result["truth_above"]["hits"],
                          result["truth_below"]["hits"],result["shortened"]["hits"],
                          result["decision"]) == (4000,3750,189,61,1446,"clear_alarm"), where)
            if result["coverage"]["m"] >= 500:
                need(result["control_pass"] and result["bias"].get("shifted_control"), where)
    need(triggers == (CONFIRM.get(cell,[]) if stage == "main" else []), (key, triggers))



def read_cell(stage, cell, first, inventory, ledger, truths):
    R = 4000 if stage == "main" else 16000
    width = 5 if cell == "a4" else 10
    count = R//width
    pairs = grid(cell)
    selected = ([7,10,12] if cell == "contrast" else [1,2,5,6]) if stage == "main" else CONFIRM[cell]
    root = base(stage)
    folder = root/"main"/cell
    logs = root/"logs"/job(stage,cell)
    expected = inventory.setdefault(logs,set())
    need(sorted(p.name for p in folder.iterdir()) == [f"{i:05d}.json.gz" for i in range(count)], folder)
    # Use the archived target for hit tests only after checking the independent integral.
    head = json.loads(contents(logs/(cell+"-summary.jsonl")).splitlines()[0])
    truth = head["truth"]["smooth"]
    need([(h,d) for h,d,t in truth] == pairs, (cell,"pair order"))
    if stage == "main":
        truths[cell] = truth
    else:
        need(encode(truth) == encode(truths[cell]), (cell,"confirmation truths"))
    discrepancy = max(abs(intercept(cell,h,d,order)-t) for h,d,t in truth for order in (160,240))
    need(discrepancy < 1e-10, (cell,"integral",discrepancy))
    check = dict(stage=stage, cell=cell, selected=selected, truth={"smooth":truth}, expected=expected)
    body, summary_sha = command(logs,"summary",start=0,end=count,**check)
    warnings = Counter()
    records, hashes = [], []
    for start in range(0,count,84):
        end = min(start+84,count)
        pub = command(logs,str(start),start=start,end=end,**check)
        need(pub == command(logs,f"{start}-verify",start=start,end=end,**check), (logs,start))
        for i in range(start,end):
            path = folder/f"{i:05d}.json.gz"
            raw = contents(path)
            digest = sha256(raw).hexdigest()
            need(pub[i] == digest, path)
            hashes.append(digest)
            ledger.append([stage,cell,i,digest])
            payload = gzip.decompress(raw)
            packet = json.loads(payload)
            meta = dict(**STAMP, stage=stage, cell=cell, chunk=i, start=i*width, stop=(i+1)*width,
                        R=R, primary=selected)
            need(set(packet) == {"meta","attempts"} and encode(packet) == payload
                 and encode(packet["meta"]) == encode(meta) and len(packet["attempts"]) == width, path)
            for r in packet["attempts"]:
                index = len(records)
                low = inspect(r,cell,index,first+index,pairs)
                warnings[low] += 1
                records.append(r)
    need(len(records) == R, folder)
    audit = dict(chunks=count, commands=1+2*len(range(0,count,84)), targets=selected,
                 max_truth_difference=discrepancy, summary_sha256=summary_sha,
                 ordered_chunk_sha256=sha256(encode(hashes)).hexdigest())
    reconcile(stage,cell,records,body,selected,truth,warnings,audit)


def main():
    authenticate()
    ledger, inventory, truths = [], {}, {}
    for stage, cells in SEEDS.items():
        for cell, seed in cells.items():
            read_cell(stage, cell, seed, inventory, ledger, truths)
        for folder, expected in inventory.items():
            if folder.parent.parent != base(stage):
                continue
            need({p.name for p in folder.iterdir() if p.name != "inflight"} == expected
                 and (not (folder/"inflight").exists() or (folder/"inflight").is_dir()), folder)
    need(len(ledger) == len({x[-1] for x in ledger}) == 8400, "ordered ledger")
    emit("complete", agreement=True, chunks=8400, main_attempts=16000, confirm_attempts=48000,
         main_primaries=15, confirm_primaries=4, ordered_sha256=sha256(encode(ledger)).hexdigest())


if __name__ == "__main__":
    main()
