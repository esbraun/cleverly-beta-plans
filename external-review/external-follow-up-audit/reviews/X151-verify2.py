"""X151 read-only verification, including concurrent worker stdout. No arguments."""
import gzip
import hashlib
import json
import math
import re
import sys
import warnings
from collections import Counter
from functools import cache
from pathlib import Path

from scipy.integrate import IntegrationWarning, quad
from scipy.optimize import brentq
from scipy.special import expit, ndtri
from scipy.stats import binom


BASE = Path(__file__).resolve().parents[1]
ROOT = BASE / "runs/R-primary-main"
SOURCE = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
PLANS = "a00696dcaf84a0fbe8d57ef8a4ec494fb4b87d30"
SCRIPT = "a1dd231de24ab1c40084ecbd6477f10368608f194ab6cde5981b73111c81bb31"
BRIEF = "30aeb5d42b6df0ff1d13432f48b3e3fdd5aff9df56e5e95ba20380c4631bfdfd"
THREADS = "BLIS_NUM_THREADS MKL_NUM_THREADS NUMEXPR_NUM_THREADS OMP_NUM_THREADS OPENBLAS_NUM_THREADS POLARS_MAX_THREADS"
# Frozen table order is the zero-based seed index. Endpoints default to supported.
DESIGN = (
    ("giant90", 600, ""), ("giant70", 600, ""), ("equal", 1000, "ate"),
    ("mix6att", 1200, "att.pooled"),
    ("mix6", 1500, "ate ey1 ey0"), ("mix6no", 1500, "ate ey1 ey0"),
    ("mix30", 1500, "ate ey1 ey0"), ("ct40", 2000, "ey0"), ("ct100", 1500, "ey0"),
    ("att6", 10000, "att.pooled att att.boundary"), ("att15", 1800, "att"),
    ("tail10", 2400, "att"), ("tail15", 4000, "att"),
    ("rare", 35000, "ate ey1"), ("rare20", 1500, ""),
    ("scale", 1500, "ate ey1"), ("scaleno", 1500, "ate ey1"),
    ("known", 1000, "ate.pooled ey1.pooled"),
)
FIELDS = set("rep key state label reason support_row fit_status status supplies_inference psi se lo hi count effective details warnings".split())


def need(ok, where):
    if not ok:
        raise ValueError(where)


def same(actual, expected, path):
    if isinstance(expected, dict):
        need(isinstance(actual, dict), f"{path}: expected mapping")
        need(expected.keys() == actual.keys(),
             f"{path}: expected keys {list(expected)}, got {list(actual)}")
        for k, v in expected.items():
            same(actual[k], v, path + "." + k)
    elif isinstance(expected, float):
        need(type(actual) in (int, float) and math.isclose(actual, expected, abs_tol=2e-10, rel_tol=2e-11),
             f"{path}: logged {actual}, independent {expected}")
    else:
        need(type(actual) is type(expected) and actual == expected,
             f"{path}: logged {actual}, independent {expected}")


def emit(**fields):
    print(json.dumps(fields, sort_keys=True, allow_nan=False, separators=(",", ":")), flush=True)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def integrate(f, lo, hi):
    return quad(f, lo, hi, epsabs=2e-12, epsrel=2e-12, limit=160)[0]


def smooth(mu, variance):
    # Collapse independent Gaussian terms before integration. Omitted mass < 2e-23.
    sd = math.sqrt(variance)
    return integrate(lambda z: math.exp(-z*z/2) * expit(mu + sd*z), -10, 10) / math.sqrt(2*math.pi)


@cache
def tail_att(b):
    # U = Phi(W0) is uniform. Integrate the two halves together after u=t^4/2.
    # The propensity normalizer has an analytic integral on [0,1].
    odds = (1 - b) / b
    mass = math.log((1 + odds) / (1 + odds * math.exp(-3))) / 3

    def integrand(t):
        u = t**4 / 2
        x = float(ndtri(u))

        def weighted(q, w):
            delta = smooth(.3 + .8*w, .41) - smooth(-.4 + .8*w, .25)
            return delta * odds / (odds + math.exp(3*q))

        return 2*t**3 * (weighted(u, x) + weighted(1-u, -x))

    return integrate(integrand, 0, 1) / mass


def targets(cell, keys):
    extra = .89 if cell in {"ct40", "ct100"} else 0
    y0, y1 = smooth(-.4, .89 + extra), smooth(.3, 1.05 + extra)
    t = {"ey0": y0, "ey1": y1, "ate": y1-y0, "att": y1-y0}
    if cell in {"tail10", "tail15"}:
        t["att"] = tail_att(.01 if cell == "tail10" else .015)
    return {k: t[k] for k in keys}


@cache
def proportion(k, n):
    need(0 <= k <= n, (k, n))
    if not n:
        return dict(hits=0, n=0, estimate=None, mcse=None, lower=None, upper=None)
    # Invert binomial tails rather than evaluating beta quantiles.
    low = brentq(lambda p: binom.sf(k-1, n, p) - .005, 0, 1, xtol=1e-14) if k else 0.
    high = brentq(lambda p: binom.cdf(k, n, p) - .005, 0, 1, xtol=1e-14) if k < n else 1.
    return dict(hits=k, n=n, estimate=k/n, mcse=math.sqrt(k*(n-k)/n**3), lower=low, upper=high)


def validate(r, rep, key, where):
    need(r.keys() == FIELDS and type(r["rep"]) is int and r["rep"] == rep and r["key"] == key, where)
    need(all(type(r[k]) is str for k in ("label", "reason", "support_row", "fit_status", "status", "details")), where)
    msgs = r["warnings"]
    need(isinstance(msgs, list) and all(isinstance(x, str) for x in msgs) and msgs == sorted(set(msgs)), where)
    for k in ("lo", "hi", "psi", "se", "count", "effective"):
        v = r[k]
        need(v is None or (type(v) is float and math.isfinite(v)), (where, k, v))
    state = r["state"]
    if state in {"invalid", "error"}:
        need(bool(r["details"]), where)
        emit(review_required=where, state=state, details=r["details"])
        return
    need(r["label"] in {"supported", "experimental"} and r["fit_status"] and r["status"]
         and r["psi"] is not None, where)
    if state == "withheld":
        need(r["supplies_inference"] is False and r["details"].startswith("ci CapabilityError:")
             and " | std_error CapabilityError:" in r["details"]
             and all(r[k] is None for k in ("lo", "hi", "se", "count")), where)
    else:
        need(state == "issued" and r["supplies_inference"] is True and not r["details"]
             and r["se"] >= 0 and r["lo"] <= r["hi"], where)
        if key == "att":
            need(1-1e-9 <= r["count"] <= 2000.000001
                 and (r["label"] != "supported" or r["count"] >= 24), where)


def completion_tokens(block, names, hashes, where):
    """Accept only a shuffle of complete, ordered print calls with matching digests."""
    # print writes the arguments, separators and final LF separately. Only the
    # durations are unknown. Try all legal lengths, including when a duration
    # abuts the next worker's duration, file name or digest with no separator.
    records = [
        ("completed", " ", name, " ", "seconds", " ", None, " ", "sha256", " ", hashes[name], "\n")
        for name in names
    ]
    width = len(records[0])

    @cache
    def consume(offset, cursors):
        if offset == len(block):
            return () if all(i == width for i in cursors) else None
        for worker, i in enumerate(cursors):
            if i == width:
                continue
            token = records[worker][i]
            if token is None:
                # round(..., 3) printed as a float, within the fit timeout.
                ends = [end for end in range(offset+3, min(len(block), offset+8)+1)
                        if re.fullmatch(r"[0-9]{1,4}\.[0-9]{1,3}", block[offset:end])
                        and float(block[offset:end]) <= 3300
                        and str(float(block[offset:end])) == block[offset:end]]
            elif block.startswith(token, offset):
                ends = [offset + len(token)]
            else:
                continue
            advanced = cursors[:worker] + (i+1,) + cursors[worker+1:]
            for end in ends:
                tail = consume(end, advanced)
                if tail is not None:
                    return (block[offset:end],) + tail
        return None

    result = consume(0, (0,)*len(names))
    consume.cache_clear()
    need(result is not None and "".join(result) == block, f"{where}: impossible stdout interleaving")
    return result


def fit_window(path, directory, names, header, footer, body):
    # Derive each expected name/digest pair independently of stdout. Check
    # the exact window again against the serial, ordered --verify command.
    verify = path.with_name(path.stem + "-verify.log")
    need(verify.with_suffix(".status").read_text().strip() == "0", verify)
    ordered = "".join("verified " + name + "\n" for name in names)
    need(verify.read_bytes() == (header + "\n" + ordered + footer).encode("ascii"), verify)
    hashes = {}
    for name in names:
        chunk = directory / name
        need(chunk.is_file() and not chunk.is_symlink(), chunk)
        hashes[name] = digest(chunk.read_bytes())
    need(len(set(hashes.values())) == len(names), f"{path}: duplicate checkpoint digest")
    n = len(names)
    expected = Counter({"completed": n, "seconds": n, "sha256": n, "elapsed": n,
                        " ": 5*n, "\n": n})
    expected.update(names)
    expected.update(hashes.values())
    actual = Counter()
    seen = set()
    merged = []
    first = opened = 0
    # A completion starts with 'completed' and issues exactly one LF. Split
    # only when all open records have finished. Preserve every physical LF.
    need(body.endswith("\n") and body.count("\n") == n, f"{path}: newline count")
    for lf in re.finditer("\n", body):
        end = lf.end()
        block = body[first:end]
        opened = block.count("completed") - block.count("\n")
        need(0 <= opened < 7, f"{path}: inconsistent concurrent worker count")
        if opened:
            continue
        group = re.findall(r"[0-9]{5}\.json\.gz", block)
        where = f"{path.name} completion bytes {first}:{end}"
        need(len(group) == block.count("\n") == len(set(group))
             and set(group) <= hashes.keys() and not seen.intersection(group), where)
        seen.update(group)
        tokens = completion_tokens(block, group, hashes, where)
        actual.update("elapsed" if re.fullmatch(r"[0-9]+\.[0-9]+", t) else t for t in tokens)
        if len(group) > 1:
            merged.append(group)
        first = end
    need(first == len(body) and seen == set(names) and actual == expected,
         f"{path}: incomplete or unexpected completion tokens")
    emit(window=path.name, assignment=path.parent.name, verified_files=n,
         completion_lfs=actual["\n"], interleaved_groups=merged)
    return hashes


def read_cell(stage, cell, keys, index, total, truth):
    directory = ROOT / stage / cell
    logdir = ROOT / "logs" / ("rmain-a" if stage == "main" else "rmain-confirm-a")
    stem = logdir / (cell + "-summary")
    need(stem.with_suffix(".status").read_text().strip() == "0", stem)
    summaries = [json.loads(line) for line in stem.with_suffix(".jsonl").read_text().splitlines()]
    header = summaries.pop(0)
    stamp = header["stamp"]
    need(stamp["python"].startswith("3.13.") and stamp["arch"] == "x86_64", stem)
    same(stamp, dict(library=SOURCE, plans=PLANS, script=SCRIPT, brief=BRIEF,
                     schema=1, workers=7, arch="x86_64", python=stamp["python"],
                     environment=dict(PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg"),
                     threads=dict.fromkeys(THREADS.split(), "1"),
                     packages={"cleverly": "0.2.11", "joblib": "1.6.0", "numpy": "2.5.4",
                               "pandas": "3.1.1", "scikit-learn": "1.9.1", "scipy": "1.18.1",
                               "threadpoolctl": "3.8.0"}), str(stem))
    nfiles = total // 50
    same(header, dict(cell=cell, stage=stage, stamp=stamp, start=0, stop=nfiles, truth=truth), str(stem))
    names = [f"{i:05}.json.gz" for i in range(nfiles)]
    need(not directory.is_symlink() and sorted(p.name for p in directory.iterdir()) == names, directory)
    hashes = {}
    windows = set()
    for path in sorted(logdir.glob(cell + "-*.log")):
        if not re.fullmatch(cell + r"-\d+\.log", path.name):
            continue
        need(path.with_suffix(".status").read_text().strip() == "0", path)
        # No stripping, whitespace folding or ignoring empty lines.
        first, sep, rest = path.read_bytes().decode("ascii").partition("\n")
        need(sep == "\n", path)
        window = json.loads(first)
        lo, hi = window["start"], window["stop"]
        need(0 <= lo < hi <= nfiles and path.name == f"{cell}-{lo}.log"
             and not windows.intersection(range(lo, hi)), path)
        windows.update(range(lo, hi))
        same(window, dict(header, start=lo, stop=hi), str(path))
        footer = f"verified range {stage} {cell} {lo} {hi}\n"
        need(rest.endswith(footer), path)
        hashes.update(fit_window(path, directory, names[lo:hi], first, footer, rest[:-len(footer)]))
    need(set(hashes) == set(names), f"{stage}/{cell}: incomplete digest log")
    data = {k: [] for k in keys}
    for chunk, name in enumerate(names):
        path = directory / name
        need(path.is_file() and not path.is_symlink(), path)
        blob = path.read_bytes()
        need(digest(blob) == hashes[name], path)
        raw = gzip.decompress(blob)
        doc = json.loads(raw)
        need(set(doc) == {"meta", "rows"} and len(doc["rows"]) == 50*len(keys)
             and json.dumps(doc, sort_keys=True, separators=(",", ":"), allow_nan=False).encode() == raw, path)
        start = 50*chunk
        same(doc["meta"], dict(stamp, stage=stage, cell=cell, R=total, start=start, stop=start+50,
                               seed_prefix=[20261219, 151, 1 if stage == "main" else 2, index],
                               keys=keys, chunk=chunk), str(path))
        for i, row in enumerate(doc["rows"]):
            offset, col = divmod(i, len(keys))
            rep, key = start+offset, keys[col]
            where = f"{stage}/{cell}/{rep}/{key}"
            validate(row, rep, key, where)
            need(row["warnings"] == doc["rows"][i-col]["warnings"], where)
            data[key].append(row)
    return data, summaries


def groups(key, data):
    yield "pooled", data
    supported = []
    for label in ("experimental", "supported", ""):
        selected = [r for r in data if r["label"] == label]
        yield label or "unclassified", selected
        if label == "supported":
            supported = [r for r in selected if r["state"] == "issued"]
    if key == "att":
        for name, lower, upper in (("boundary", 24, 32), ("floor_to_2x", 24, 48), ("2x_to_4x", 48, 96)):
            yield name, [r for r in supported if lower <= r["count"] < upper]


def decision(report):
    if not report["primary"]:
        return "descriptive"
    n = report["coverage"]["n"]
    if n < 500:
        return "insufficient"
    upper = report["coverage"]["upper"]
    lost = report["coverage"]["hits"] - report["shortened"]["hits"]
    sensitive = report["shortened"]["upper"] < .95 and lost >= (n+19)//20
    near = report["coverage"]["estimate"] < .95 and .948 <= upper <= .952
    report.update(control_pass=sensitive, near_line=near, alarm=upper < .95,
                  request_4R=near and report["stage"] == "main")
    if not sensitive:
        return "inconclusive_control"
    if report["request_4R"]:
        return "pending_4R"
    if upper < .948:
        return "clear_alarm"
    return "no_clear_confirmation" if report["stage"] == "confirm" else "no_alarm"


def describe(identity, total, group, rows, target, primary, errors):
    issued = [r for r in rows if r["state"] == "issued"]
    states = Counter(r["state"] for r in rows)
    m = len(issued)
    hits = sum(r["lo"] <= target <= r["hi"] for r in issued)
    # Invert the affine contraction around each estimate.
    short = sum(r["lo"] <= 4*target - 3*r["psi"] <= r["hi"] for r in issued)
    out = dict(identity, attempts=total, group=group, selected=len(rows), primary=primary,
               states={s: states[s] for s in ("issued", "withheld", "invalid", "error")},
               warned=sum(bool(r["warnings"]) for r in rows), requires_error_review=bool(errors),
               statuses=dict(Counter(r["fit_status"]+"/"+r["status"] for r in rows)),
               truth=target, coverage=proportion(hits, m), shortened=proportion(short, m),
               yield_all=proportion(hits, total), issuance=proportion(m, total))
    if m:
        mean = math.fsum(r["psi"] for r in issued)/m
        sd = math.sqrt(math.fsum((r["psi"]-mean)**2 for r in issued)/(m-1)) if m > 1 else None
        rms = math.sqrt(math.fsum(r["se"]**2 for r in issued)/m)
        out.update(mean_error=mean-target, rms_se_over_sd=rms/sd if sd else None,
                   bias_mcse=sd/math.sqrt(m) if m > 1 else None)
    out["decision"] = decision(out)
    return out


def check_cell(stage, index, findings):
    cell, total, comparisons = DESIGN[index]
    if stage == "confirm":
        need(cell == "tail15", cell)
        total *= 4
    keys = ["ate"]
    if not cell.startswith("giant"):
        keys.extend(["ey1", "ey0"])
    if "att" in comparisons:
        keys.append("att")
    endpoints = {s if "." in s else s+".supported" for s in comparisons.split()}
    truth = targets(cell, keys)
    data, logs = read_cell(stage, cell, keys, index, total, truth)
    seen = set()
    for key, all_rows in data.items():
        identity = dict(stage=stage, cell=cell, key=key)
        where = f"{stage}/{cell}/{key}"
        errors = sum(r["state"] in ("error", "invalid") for r in all_rows)
        findings["invalid_or_error"] += errors
        messages = Counter(msg for r in all_rows for msg in r["warnings"])
        problems = Counter(r["details"] for r in all_rows if r["details"])
        same(logs.pop(0), dict(identity, attempts=total, review_errors=errors,
                               top_warning_reasons=[list(pair) for pair in messages.most_common(3)],
                               top_exceptions=[list(pair) for pair in problems.most_common(3)]), where)
        if key == "ate" and (cell.startswith("giant") or cell == "equal"):
            if cell == "equal":
                success = sum(r["state"] == "issued" for r in all_rows)
            else:
                success = sum(r["state"] == "withheld" and r["status"] == "no_cluster_variance_plugin"
                              and r["supplies_inference"] is False for r in all_rows)
            check = dict(identity, expected_status_rate=proportion(success, total),
                         supported_issued=sum(r["label"] == "supported" and r["state"] == "issued"
                                              for r in all_rows), unexpected=total-success)
            same(logs.pop(0), check, where+".contract")
            emit(contract=check)
            findings["unexpected_status"] += total-success
        for group, rows in groups(key, all_rows):
            name = key+"."+group
            primary = name in endpoints
            path = where+"/"+group
            report = describe(identity, total, group, rows, truth[key], primary, errors)
            same(logs.pop(0), report, path)
            findings["groups_checked"] += 1
            if primary:
                seen.add(name)
                findings["primary_checked"] += 1
                if report.get("request_4R"):
                    findings["requests"].append(path)
                if report["decision"] == "clear_alarm":
                    findings["clear_alarms"].append(path)
                if report["decision"] in {"insufficient", "inconclusive_control", "no_clear_confirmation"}:
                    findings["inconclusive"].append(path)
            if primary or key == "att" or (key in {"ate", "ey1"} and cell in {"scale", "scaleno", "known"}):
                categories = Counter(c for r in rows for c in sorted({w.partition(":")[0] for w in r["warnings"]}))
                labels = Counter(r["label"] for r in rows)
                support_rows = Counter(r["support_row"] for r in rows)
                emit(comparison=report, warning_categories=dict(categories),
                     public_labels=dict(labels), support_rows=dict(support_rows))
    need(not logs and endpoints == seen, f"{stage}/{cell}: summary or endpoint mismatch")
    emit(checked=stage+"/"+cell, attempts=total, files=total//50, truth=truth,
         most_common_warnings=Counter(w for r in data["ate"] for w in r["warnings"]).most_common(3))
    findings["attempts"] += total
    findings["chunks"] += total//50


def main():
    need(len(sys.argv) == 1, "no arguments expected")
    warnings.simplefilter("error", IntegrationWarning)
    need(digest((BASE/"briefs/R-primary-main.md").read_bytes()) == BRIEF, "changed declaration")
    need(digest((BASE/"probes/R/primary_main.py").read_bytes()) == SCRIPT, "changed driver")
    need(not any(ROOT.rglob(".pending-*")), "unresolved pending checkpoint")
    need({p.name for p in (ROOT/"main").iterdir()} == {d[0] for d in DESIGN}, "missing or unexpected main cell")
    emit(source=SOURCE, plans=PLANS, script=SCRIPT, brief=BRIEF)
    findings = dict(chunks=0, attempts=0, groups_checked=0, primary_checked=0, invalid_or_error=0,
                    unexpected_status=0, requests=[], clear_alarms=[], inconclusive=[])
    for index in range(len(DESIGN)):
        check_cell("main", index, findings)
    need((findings["attempts"], findings["chunks"]) == (70100, 1402), findings)
    confirm = ROOT/"confirm"
    if not confirm.exists():
        need(not (ROOT/"logs/rmain-confirm-a").exists(), "confirmation logs without checkpoints")
    if confirm.exists():
        need({p.name for p in confirm.iterdir()} == {"tail15"}
             and "main/tail15/att/supported" in findings["requests"], "unexpected confirmation")
        check_cell("confirm", 12, findings)
        need((findings["attempts"], findings["chunks"]) == (86100, 1722), findings)
    pending = [p for p in findings["requests"] if not (confirm.exists() and p == "main/tail15/att/supported")]
    emit(verified_summaries=findings, confirmation_checked=confirm.exists(), pending=pending)
    need(not findings["invalid_or_error"] and not findings["unexpected_status"], "manual review required")


if __name__ == "__main__":
    main()
