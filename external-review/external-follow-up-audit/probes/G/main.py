"""G main, one serial shard. See briefs/G-main.md for the launch and stop rules."""

import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout, redirect_stderr
from dataclasses import replace
import gzip
import io
import json
import math
import os
from pathlib import Path
import re
import sys
import time
from unittest.mock import patch
import warnings

import numpy as np
from scipy.stats import beta, binom

import calibration as cal

BASE = 7121902
PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
VERSION = "G-main-1"
ROOT = Path("runs/G-main")
P_TESTS = ("continuous", "binary", "panel", "survival")
REASSIGN = "reassignment"
GEN = ("dummy_outcome", "simulated_outcome", "plasmode")
NEGC = "negative_control_outcome"
FUTURE = "future_treatment"


class Stop(RuntimeError):
    """Only constant, path-free codes are published."""


def require(ok, reason):
    if not ok:
        raise Stop(reason)


def dumps(obj):
    return json.dumps(obj, allow_nan=False, separators=(",", ":"), sort_keys=True)


def check_probability(p):
    require(isinstance(p, (int, float)) and 0 <= p <= 1, "invalid-probability")
    return p < 0.05


def outside(reading):
    lo, hi = reading["band"]
    return reading["lower"] > hi or reading["upper"] < lo


class Stages:
    """Flush each pilot-format line to an exclusive partial without system messages."""

    def __init__(self, stream, cell, index):
        self.stream = stream
        self.cell = cell
        self.index = index
        self.rows = []
        self.buf = ""

    def flush(self):
        self.stream.flush()

    def write(self, text):
        self.buf += text
        while "\n" in self.buf:
            line, self.buf = self.buf.split("\n", 1)
            row = json.loads(line)
            require((row["cell"], row["base"], row["index"]) ==
                    (self.cell, BASE, self.index), "misidentified-stage")
            # Keep typed numbers and flags. Never persist raw exception text or paths.
            for field in ("base", "cell", "index", "detail", "evidence", "error",
                          "first_failure", "expected", "duration", "seconds"):
                row.pop(field, None)
            if row["stage"] != REASSIGN:
                row.pop("scope", None)
            require(not re.search(r"(/home/|/tmp/|/workspace/|[A-Za-z]:\\\\|gs://|https?://)",
                                  dumps(row)), "unexpected-path")
            self.stream.write(dumps(row) + "\n")
            self.flush()
            self.rows.append(row)
        return len(text)


def observe(cell, index, stages):
    """Run the unchanged trial. Capture inputs for supplementary decision tests."""
    refute = cal.refute
    subset_record = cal.MODULE._subset_record
    law_fit = cal.ReassignmentLaw.fit
    saved = {}

    def traced_record(**kwargs):
        require("subset" not in saved, "extra-subset")
        saved["subset"] = kwargs
        return subset_record(**kwargs)

    def traced_law(self, result, **kwargs):
        law = law_fit(self, result, **kwargs)
        require("law" not in saved, "extra-law")
        saved["law"] = (law, kwargs["seed"])
        return law

    def traced_refute(fit, **request):
        name, = request["tests"]
        if name in (*GEN, REASSIGN) and "first" not in saved:
            if name == REASSIGN:
                with patch.object(cal.ReassignmentLaw, "fit", traced_law):
                    report = refute(fit, **request)
            else:
                report = refute(fit, **request)
            saved["first"] = (fit, request, report[name])
            return report
        if name == "subset":
            saved["se"] = fit[request["estimand"]].plugin_std_error
            with patch.object(cal.MODULE, "_subset_record", traced_record):
                return refute(fit, **request)
        return refute(fit, **request)

    with redirect_stdout(stages), patch.object(cal, "refute", traced_refute):
        cal.trial(cell, BASE, index, controls=index < 100)
    require(not stages.buf and all(row["complete"] for row in stages.rows), "incomplete-stage")
    return saved


def subset_controls(cell, saved, clean):
    """Reuse the exact 20 draws, original eligibility and descriptive-only flags."""
    args = saved["subset"]
    require(len(args["fits"]) == 20 and not args["is_ratio"], "unexpected-subset")
    out = {}
    for key, factor in (("half", 0.5), ("double", 2.0)):
        reading = cal.MODULE._subset_scatter(
            args["fits"], saved["se"] * factor, args["units"], args["size"], False)
        report = cal.MODULE._subset_record(**dict(args, reading=reading))
        p = report.statistic_pvalue
        reject = check_probability(p)
        require(math.isclose(p, clean[key + "_se_p"], abs_tol=1e-10) and
                reject == check_probability(clean[key + "_se_p"]) and
                math.isclose(report.statistic, clean["statistic"] / factor, abs_tol=1e-10),
                "subset-arithmetic")
        expected = ("failed" if reject else "passed") if cell == "survival" else "descriptive"
        require(report.verdict == expected and report.rung == clean["rung"], "subset-decision")
        out[key] = dict(p=p, rho=report.statistic, verdict=report.verdict, rung=report.rung)
    return out


def band_controls(cell, saved):
    """Synthetic records with known moments isolate each decision. No learner refits."""
    fit, request, clean = saved["first"]
    ids = tuple((r.replicate, r.seed) for r in clean.records)
    require(len(ids) == 400, "record-count")
    truth = 0.5 if cell in ("simulated_outcome", "plasmode") else 0.0
    nuisance = None
    if cell == REASSIGN:
        frozen, seed = saved["law"]
        nuisance = np.vstack((frozen.propensity, frozen.unit_means.T))

        def use_frozen(self, result, **opts):
            require(result is fit and opts["seed"] == seed, "law-identity")
            calls["law"] += 1
            return frozen

    out = {}
    for target in ("anchor", "bias", "se_ratio", "coverage"):
        tail, a = (72, 2.2) if target == "coverage" else (20, 2.5)
        b = math.sqrt((399 - tail * a**2) / (400 - tail))
        d = 0.4 if target == "bias" else 0.0
        ratio = 0.65 if target == "se_ratio" else 1.0
        records = tuple(
            replace(r, estimate=truth + 0.06 * (d + (-1 if i % 2 else 1) * (a if i < tail else b)),
                    std_error=0.06 * ratio, nuisance=nuisance)
            for i, r in enumerate(clean.records))
        calls = Counter()

        def inject(result, *, test, draws, **kwargs):
            require(result is fit and test == cell and tuple(draws) == ids, "draw-identity")
            calls["inject"] += 1
            return records, ()

        with patch.object(cal.MODULE, "_run_empirical_refits", inject):
            if cell == REASSIGN:
                with patch.object(cal.ReassignmentLaw, "fit", use_frozen):
                    report = cal.refute(fit, **request)[cell]
            else:
                report = cal.refute(fit, **request)[cell]
        require(calls["inject"] == 1 and calls["law"] == int(cell == REASSIGN)
                and len(report.records) == 400 and not report.failures and report.rung == "L2"
                and abs(report.declared_effect - truth) < 1e-10, "band-replay")
        expected = {"bias": d, "se_ratio": ratio, "coverage": 1 - tail / 400}
        require({r.name: tuple(r.band) for r in report.readings} == cal.BANDS, "band-names")
        observed = {}
        for r in report.readings:
            require(abs(r.estimate - expected[r.name]) < 1e-9
                    and bool(r.inside) == (r.name != target)
                    and (r.band[0] <= r.lower <= r.upper <= r.band[1]) == (r.name != target)
                    and (r.upper < r.band[0] or r.lower > r.band[1]) == (r.name == target),
                    "unisolated-band")
            if cell == REASSIGN:
                require(r.carries_verdict, "reassignment-band-withheld")
            observed[r.name] = [r.estimate, r.lower, r.upper]
        anchor = "no_confident_fail" if cell == REASSIGN else "passed"
        require(report.verdict == (anchor if target == "anchor" else "failed"), "band-decision")
        out[target] = dict(verdict=report.verdict, intervals=observed)
    return out


def endpoints(cell, index, stages, extra):
    """Return binary observations grouped by label, rule, rung and role."""
    rows = {(r["stage"], r.get("case", r.get("scale"))): r for r in stages}
    require(len(rows) == len(stages), "duplicate-stage")
    controls = index < 100
    expected = {"continuous": (4, 6), "binary": (4, 6), "panel": (5, 8),
                "survival": (3, 4), "descriptive": (8, 8), REASSIGN: (2, 4)}
    require(len(rows) == expected.get(cell, (2, 4))[int(controls)], "stage-count")
    primary = rows[("null" if cell == REASSIGN else "base", None)]
    result = {}

    def add(rule, role, row, value, label=primary):
        key = "|".join((label["support"], row["rung"], rule, role))
        require(key not in result, "duplicate-endpoint")
        result[key] = int(bool(value))

    if cell in P_TESTS:
        for name, alternative in (("placebo", "stale"), (NEGC, "hidden"), (FUTURE, "hidden")):
            if (name == NEGC and cell == "survival") or (name == FUTURE and cell != "panel"):
                continue
            row = rows[name, "null"]
            add(name, "null", row, check_probability(row["p"]))
            if controls:
                row = rows[name, alternative]
                add(name, alternative, row, check_probability(row["p"]))
        row = rows["subset", "null"]
        add("subset", "null", row, check_probability(row["p"]))
        if controls:
            for key in ("half", "double"):
                add("subset", key, row, check_probability(extra[key]["p"]))
    elif cell == "descriptive":
        clean = rows["random_common_cause", "null"]
        leak = rows["random_common_cause", "leak"]
        stable = rows["bootstrap_stability", "null"]
        add("random_common_cause", "leak", leak, abs(clean["mean"] - leak["mean"]) > .2)
        add("bootstrap_stability", "spread", stable, stable["sd"] > 0)
        add("bootstrap_measurement_error", "zero", stable, rows["paired", 0.0]["max_abs"] < 1e-10)
        add("bootstrap_measurement_error", "noise", stable, rows["paired", 4.0]["drift"] > .10)
    else:
        cases = ("null",) if not controls else (
            ("null", "interaction") if cell == REASSIGN else ("null", "bias", "small_se"))
        for case in cases:
            row = rows[cell, case]
            readings = row["readings"]
            failed = row["verdict"] == "failed"
            if cell == REASSIGN:
                label = rows[case, None]
                require(failed == any(outside(r) for r in readings.values()), "fail-only-verdict")
                add(cell, case + "_tie", row, row["selection"]["yours tied"], label)
                if case == "interaction":
                    add(cell, "interaction_bias", row, failed and outside(readings["bias"]), label)
            else:
                require(failed == any(not r["inside"] for r in readings.values()), "joint-verdict")
                if case != "null":
                    for name in (("bias",) if case == "bias" else ("se_ratio", "coverage")):
                        add(cell, case + "_" + name, row, failed and not readings[name]["inside"])
            if case == "null":
                add(cell, "null", row, failed)
    return result


def location(cell, index):
    return ROOT / cell / f"{index:03d}.json.gz"


def identity(cell, index):
    return dict(version=VERSION, pin=PIN, base=BASE, cell=cell, index=index)


def load(cell, index):
    path = location(cell, index)
    require(not path.with_name(f"{index:03d}.part").exists(), "unresolved-partial")
    require(not path.with_name(f"{index:03d}.pending").exists(), "unresolved-publication")
    data = json.loads(gzip.decompress(path.read_bytes()))
    require(data["id"] == identity(cell, index) and data["complete"] is True, "wrong-checkpoint")
    require(all(r["complete"] and not r["problems"] for r in data["stages"]), "incomplete-checkpoint")
    if index < 100 and cell in (*GEN, REASSIGN):
        require(set(data["controls"]) == {"anchor", *cal.BANDS}, "missing-band-controls")
    require(data["events"] == endpoints(cell, index, data["stages"], data["controls"]),
            "checkpoint-event-mismatch")
    return data


def checkpoint(cell, index):
    path = location(cell, index)
    partial = path.with_name(f"{index:03d}.part")
    pending = path.with_name(f"{index:03d}.pending")
    require(not partial.exists() and not pending.exists(), "unresolved-partial")
    if path.exists():
        load(cell, index)
        return "verified"
    path.parent.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    with partial.open("x", encoding="utf-8") as stream:
        stream.write(dumps(identity(cell, index)) + "\n")
        stream.flush()
        capture = Stages(stream, cell, index)
        with warnings.catch_warnings(record=True) as warnings_seen, redirect_stderr(io.StringIO()):
            warnings.simplefilter("always")
            saved = observe(cell, index, capture)
            extra = {}
            if index < 100:
                if cell in P_TESTS:
                    clean = next(r for r in capture.rows if r["stage"] == "subset")
                    extra = subset_controls(cell, saved, clean)
                elif cell in (*GEN, REASSIGN):
                    extra = band_controls(cell, saved)
            events = endpoints(cell, index, capture.rows, extra)
        obj = dict(id=identity(cell, index), stages=capture.rows, controls=extra,
                   events=events, complete=True, seconds=round(time.monotonic() - start, 3),
                   warnings=dict(Counter(w.category.__name__ for w in warnings_seen)))
        with pending.open("xb") as blob:
            blob.write(gzip.compress(dumps(obj).encode(), compresslevel=5, mtime=0))
            blob.flush()
            os.fsync(blob.fileno())
    # Publish without overwriting a competing process. No successful index is regenerated.
    os.link(pending, path)
    pending.unlink()
    partial.unlink()
    load(cell, index)
    return "saved"


def rate(hits, n):
    p = hits / n
    lower = 0.0 if not hits else float(beta.ppf(.005, hits, n - hits + 1))
    upper = 1.0 if hits == n else float(beta.ppf(.995, hits + 1, n - hits))
    return dict(count=hits, n=n, rate=p, mcse=math.sqrt(p * (1 - p) / n),
                exact99=[lower, upper])


def summary(cell):
    """Only complete, label-specific groups of 500 receive screening tails."""
    totals = defaultdict(list)
    warnings_seen = Counter()
    times = []
    ties = defaultdict(list)
    for i in range(100 if cell == "descriptive" else 500):
        data = load(cell, i)
        for key, val in data["events"].items():
            totals[key].append(val)
        if cell == REASSIGN:
            rows = {(r["stage"], r.get("case")): r for r in data["stages"]}
            for case in (("null", "interaction") if i < 100 else ("null",)):
                r = rows[cell, case]
                key = "|".join((rows[case, None]["support"], r["rung"], case,
                                "tied" if r["selection"]["yours tied"] else "untied"))
                ties[key].append(r["verdict"] == "failed" and
                                 (case == "null" or outside(r["readings"]["bias"])))
        warnings_seen.update(data["warnings"])
        times.append(data["seconds"])
    table = {}
    for key, values in sorted(totals.items()):
        _, rung, rule, role = key.split("|")
        hits = sum(values)
        stats = rate(hits, len(values))
        if role == "null" and rung == "L2" and len(values) == 500:
            p = (.122 if cell == "survival" else .10 if rule in GEN else
                 .02 if rule == REASSIGN else .05)
            stats.update(reference=p, exact_tail=float(binom.sf(hits - 1, 500, p)))
        table[key] = stats
    return dict(cell=cell, base=BASE, trials=len(times), seconds=sum(times),
                warnings=dict(warnings_seen), events=table,
                reassignment_by_tie={k: rate(sum(v), len(v)) for k, v in ties.items()})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("cells", help="comma-separated names in pilot order")
    parser.add_argument("start", type=int)
    parser.add_argument("stop", type=int)
    parser.add_argument("--shard", type=int, default=0)
    parser.add_argument("--shards", type=int, default=1)
    parser.add_argument("--summarize", action="store_true")
    args = parser.parse_args()
    cells = args.cells.split(",")
    require(cells == [c for c in cal.CELLS if c in cells], "unknown-repeated-or-unordered-cells")
    limit = 100 if "descriptive" in cells else 500
    require(0 <= args.start < args.stop <= limit, "range")
    require(0 <= args.shard < args.shards <= 7, "shard")
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        require(os.getenv(key) == "1", "thread-limit")
    if args.summarize:
        require(args.shards == 1 and args.start == 0 and args.stop == limit and
                ("descriptive" not in cells or len(cells) == 1), "summary-needs-full-range")
        for cell in cells:
            print(dumps(summary(cell)), flush=True)
        return
    for index in range(args.start, args.stop):
        if index % args.shards != args.shard:
            continue
        for cell in cells:
            if os.getenv("G_AUDIT_HOLD") and Path(os.environ["G_AUDIT_HOLD"]).exists():
                raise Stop("sibling-shard-stopped")
            print(f"begin {cell} {index:03d}", flush=True)
            status = checkpoint(cell, index)
            print(f"{status} {cell} {index:03d}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        # Detailed partials stay with the affected index. No paths or traceback in public logs.
        print("stopped", type(exc).__name__, str(exc) if isinstance(exc, Stop) else "",
              file=sys.stderr, flush=True)
        sys.exit(1)
