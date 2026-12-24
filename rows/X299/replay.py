"""X299 fixed-input replay. Run only via replay.sh after release."""

import hashlib
import importlib.metadata
import json
import math
import os
import platform
import statistics
import sys
from pathlib import Path

CASES = {"inter30n10warm": (30, 465, 480), "linear70n10warm": (70, 70, 240)}
ARMS = ("baseline", "candidate")
THREADS = [
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "BLIS_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "POLARS_MAX_THREADS",
]


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def adapt(source):
    # Keep the reviewed timing windows, report, instrumentation and sampler intact.
    def replace(old, new):
        nonlocal source
        require(source.count(old) == 1, "archive drift")
        source = source.replace(old, new)

    replace("projection_budgets(ctx, width, expected)\n\n", "pass\n\n")
    replace('expected = projection_payload(result, width, "native")', "pass")
    replace(
        'test_slower_than_fit=not opts["linear"]',
        'test_slower_than_fit=baseline and not opts["linear"]',
    )
    replace(
        "intercept_scans=[width+1, 1]",
        "intercept_scans=[width+1 if baseline else 1, 1]",
    )
    replace("text=str(report)[:3000]", "text=None")
    replace(
        'log("wald", index=index,', 'log("wald", index=index, complete=encode(test),'
    )
    replace(
        "import cleverly\n    watcher",
        "import cleverly\n    verify(cleverly)\n    watcher",
    )
    return compile(source, "archive/probe.py", "exec")


def run(pins, folder, arm, task, library):
    from dataclasses import asdict

    require(sys.version_info[:2] == (3, 13) and sys.platform == "linux", "runtime")
    require(all(os.environ[key] == "1" for key in THREADS), "threads")
    src = (Path(library) / "src").resolve()
    sys.path.insert(0, str(src))
    archive = folder / "archive"
    sys.argv = ["probe.py", task, "projectionwarm", str(archive)]

    def verify(module):
        require(
            Path(module.__file__).resolve() == src / "cleverly/__init__.py",
            "wrong import",
        )
        cpu = next(
            line.split(":", 1)[1].strip()
            for line in Path("/proc/cpuinfo").read_text().splitlines()
            if line.startswith("model name")
        )
        require(os.cpu_count() == 8, "worker size")
        packages = sorted(
            (d.name, d.version) for d in importlib.metadata.distributions()
        )
        meta = {
            "pins": pins,
            "arm": arm,
            "task": task,
            "stage": "identity",
            "threads": dict.fromkeys(THREADS, 1),
            "python": platform.python_version(),
            "cpu_model": cpu,
            "machine": platform.machine(),
            "cpus": os.cpu_count(),
            "lock": digest(src.parent / "uv.lock"),
            "driver": digest(Path(__file__)),
            "launcher": digest(Path(__file__).with_suffix(".sh")),
            "sources": digest(archive / "sources"),
            "packages": hashlib.sha256(json.dumps(packages).encode()).hexdigest(),
            "versions": {
                key: importlib.metadata.version(key)
                for key in ("numpy", "scipy", "pandas", "scikit-learn", "psutil")
            },
        }
        print(json.dumps(meta), flush=True)

    code = adapt((archive / "probe.py").read_text())
    exec(  # noqa: S102 - launcher verifies the archived Git blob before adaptation
        code,
        {
            "__name__": "__main__",
            "baseline": arm == "baseline",
            "verify": verify,
            "encode": asdict,
        },
    )


def calls(record, count):
    for key, value in {
        "calls": 60,
        "fit_calls": 30,
        "fit_rows": 180000,
        "predict_calls": 0,
        "predict_proba_calls": 30,
        "predict_proba_rows": 30000,
    }.items():
        require(record[key] == count * value, key)


def positive(value):
    require(math.isfinite(value) and value > 0, "invalid duration")
    return value


def validate(pins, folder, arm, task):
    k, df, cap = CASES[task]
    require((folder / "status").read_text().strip() == "0", "exit")
    require("Exit status: 0" in (folder / "time").read_text(), "GNU time")
    events = [
        json.loads(line) for line in (folder / "events.jsonl").read_text().splitlines()
    ]
    identity = events[0]
    require(
        identity["stage"] == "identity"
        and identity["pins"] == pins
        and identity["arm"] == arm
        and identity["task"] == task,
        "identity",
    )
    require(identity["sources"] == digest(folder / "archive/sources"), "sources")
    require(identity["threads"] == dict.fromkeys(THREADS, 1), "threads")
    require(all(e["task"] == task for e in events), "mixed task")
    require(
        events[-1]["stage"] == "finished" and events[-1]["status"] == "completed",
        "partial",
    )

    def select(stage, count=1):
        rows = [e for e in events if e["stage"] == stage]
        require(len(rows) == count, stage)
        return rows

    (start,) = select("start")
    require(start["cap"] == cap and start["address_limit"] == 12 * 2**30, "limits")
    (config,) = select("settings")
    require(
        config["jobs"] == 1 and config["budget"] is None and config["learner"] == "L0",
        "setup",
    )
    require(
        config["data"]
        == {"family": "point", "n": 10000, "outcome": "binary", "p": 100},
        "law",
    )
    basis = "linear" if k == 70 else "interactions"
    require(
        config["options"] == {"method": "tmle", "basis": basis, "curve": True, "k": k},
        "basis",
    )
    (plan,) = select("plan")
    require(plan["fits"] == 30 and plan["exact"], "plan")
    (resources,) = select("resources")
    require(resources["parent_attempts"] == 120, "attempts")
    calls(resources["calls"], 4)
    calls(select("scans_end")[0]["calls"], 4)

    phases = ["data", "build", "plan"]
    for i in range(4):
        phases.extend([f"fit{i}", f"report{i}"])
    phases.extend(["count_scans", "single_scan"])
    timeline = []
    elapsed = {}
    active = None
    for e in events:
        stage = e["stage"]
        if stage == "enter":
            require(active is None, "nested")
            active = e["phase"]
            timeline.append(active)
        elif stage == "part":
            require(active and active.startswith("report"), "part outside report")
            name = active + "." + e["name"]
            timeline.append(name)
            elapsed[name] = positive(e["elapsed"])
        elif stage == "exit":
            require(active == e["phase"] and e["peak"]["pss"] > 0, "phase")
            elapsed[active] = positive(e["elapsed"])
            active = None
    expected = []
    for name in phases:
        expected.append(name)
        if name.startswith("report"):
            expected.extend(name + "." + op for op in ("test", "curve", "interval"))
    require(timeline == expected and active is None, "stage order")

    observations = []
    tests = []
    for i, (fit, report, wald) in enumerate(
        zip(select("fit", 4), select("report", 4), select("wald", 4))
    ):
        require(
            i == fit["index"] == report["index"] == wald["index"]
            and report["rows"] == 4,
            "pair",
        )
        require(
            fit["workers"] == 1 and fit["widest_learner_input"] == 355, "learner setup"
        )
        calls(fit, 1)
        require(
            wald["post_calls"] == 0 and wald["attempts"] == 30 * (i + 1), "report calls"
        )
        test = wald["complete"]
        require(
            test["df"] == df
            and test["scale"] == "difference"
            and len(test["terms"]) == df
            and test["reference_df"] is None
            and math.isfinite(test["residual_margin"])
            and math.isfinite(test["statistic"])
            and test["statistic"] >= 0
            and 0 <= test["p_value"] <= 1,
            "Wald",
        )
        tests.append(test)
        wall = elapsed[f"fit{i}"]
        require(math.isclose(wall, fit["wall"], abs_tol=0.01), "fit clocks")
        union = positive(fit["learner_seconds_union"])
        row = {
            "fit": wall,
            "union": union,
            "remainder": positive(wall - union),
            "report": elapsed[f"report{i}"],
        }
        for op in ("test", "curve", "interval"):
            row[op] = elapsed[f"report{i}.{op}"]
        require(
            row["test"] + row["curve"] + row["interval"] <= row["report"],
            "report clock",
        )
        row["ratio"] = row["test"] / wall
        observations.append(row)
    require(all(test == tests[0] for test in tests), "native drift")

    reads = df + 2 if arm == "baseline" else 1
    controls = []
    for i, record in enumerate(select("scans", 2)):
        require(
            record["reuse"] == bool(i)
            and record["reads"] == reads
            and record["scans"] == (1 if i else reads)
            and record["named"] == 1
            and record["intercepts"] == [0]
            and record["identical"],
            "scan controls",
        )
        controls.append(
            {
                "reads": reads,
                "scans": record["scans"],
                "seconds": elapsed[phases[-2 + i]],
                "identical": True,
                "intercepts": [0],
            }
        )
    warm = observations[1:]
    med = {key: statistics.median(row[key] for row in warm) for key in warm[0]}
    ratio = med["test"] / med["fit"]
    expected_above = arm == "baseline" and k == 30
    flags = [
        i
        for i, row in enumerate(observations)
        if (row["ratio"] <= 1 if expected_above else row["ratio"] >= 1)
    ]
    public = tests[0].copy()
    terms = public.pop("terms")
    public["terms_sha256"] = hashlib.sha256(json.dumps(terms).encode()).hexdigest()
    return {
        "identity": identity,
        "wald": public,
        "controls": controls,
        "cold": observations[0],
        "warm": warm,
        "medians": med,
        "ratio_of_medians": ratio,
        "direction_review_indices": flags,
        "build": elapsed["build"],
        "plan": elapsed["plan"],
        "sensitivity": med["test"] / (med["fit"] + elapsed["build"] + elapsed["plan"]),
        "reuse_below_fit": controls[1]["seconds"] < med["fit"],
        "planned_fits": plan["fits"],
        "calls": resources["calls"],
        "post_calls": 0,
        "warnings": resources["warnings"],
        "process_peak": resources["metrics"]["whole"],
        "max_self_rss_kib": resources["max_self_rss_kib"],
    }


def save(path, result):
    text = json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if path.exists():
        require(path.read_text() == text, "changed receipt")
    else:
        with path.open("x") as stream:
            stream.write(text)


def main():
    mode, rev, base, candidate, out, *args = sys.argv[1:]
    pins = {"plans": rev, "baseline": base, "candidate": candidate}
    require(base != candidate, "arms")
    root = Path(out)
    if args:
        arm, task, *extra = args
        require(arm in ARMS and task in CASES, "case")
        folder = root / f"{arm}-{task}"
        if mode == "run":
            run(pins, folder, arm, task, *extra)
        else:
            require(mode == "check" and not extra, "mode")
            save(folder / "cell.json", validate(pins, folder, arm, task))
        return
    require(mode == "check", "mode")
    results = {}
    environments = []
    for task in CASES:
        pair = {}
        for arm in ARMS:
            folder = root / f"{arm}-{task}"
            cell = validate(pins, folder, arm, task)
            save(folder / "cell.json", cell)
            pair[arm] = cell
            environments.append(
                {k: v for k, v in cell["identity"].items() if k not in ("arm", "task")}
            )
        require(pair["baseline"]["wald"] == pair["candidate"]["wald"], "cross-arm Wald")
        results[task] = pair
    require(all(env == environments[0] for env in environments), "environment mismatch")
    save(root / "summary.json", results)


if __name__ == "__main__":
    main()
