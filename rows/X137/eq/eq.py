"""X137 equivalence runs: which registered studies reach the changed code, and paired replicates.

    eq.py count CODE OUT            one replicate of every phase of every registered study at CODE,
                                    counting GLM.fit and closed hazard-scale calls in process
    eq.py run CODE OUT PLAN [R]     R (default 10) replicates of each phase PLAN lists
    eq.py plan COUNTS PLAN          write PLAN from the counts, with the hazard_multinode control
    eq.py compare BASE CAND REPORT  the agreement of section 4 of plan-remaining.md

CODE is a cleverly-tmle worktree with the study files. Run with one BLAS thread. Every phase runs in
its own process, four at a time (JOBS), and a phase whose output exists is skipped, so a stopped run
resumes. A property generator without a replicate argument is cut at its shared loop (``capped``). A phase past LIMIT seconds is reported as TIMEOUT and left for a longer run (LIMIT=...).
"""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

JOBS, LIMIT = int(os.environ.get("JOBS", 4)), int(os.environ.get("LIMIT", 1800))
THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")
PHASES = ("primary", "property")


def capped(make, given, r):
    """A generator that takes no replicate count, on the first ``r`` replicates of each cell.

    Every property loop passes through ``replication._property_loop``, so the keys are cut there and
    each fit's rows are kept. What the generator does with the rows afterwards (calibration controls,
    coverage checks) needs the full count and may raise; the kept rows are then the output.
    """
    import collections, pandas as pd
    from tests.studies.evidence import replication
    loop, kept = replication._property_loop, []
    def rows_of(value):
        if isinstance(value, pd.DataFrame): return value.to_dict("records")
        if isinstance(value, dict): return [value]
        if isinstance(value, (list, tuple)): return [row for item in value for row in rows_of(item)]
        return []
    def cut(keys, fit_one, **k):
        seen, first = collections.defaultdict(set), []
        for key in keys:
            done, at = seen[k["cell_of"](key)], k["replicate_of"](key)
            if at in done or len(done) < r: done.add(at); first.append(key)
        def fit(*a):
            value = fit_one(*a); kept.extend({"loop": k.get("label", "properties"), **row} for row in rows_of(value)); return value
        return loop(first, fit, **{**k, "n_jobs": 1, "checkpoint": None})
    replication._property_loop, result, note = cut, (), ""
    try: result = make(**given)
    except Exception as error:
        note = f"{type(error).__name__}: {str(error)[:300]}"
        if not kept: raise
    return result, pd.DataFrame(kept), note


def child(mode, slug, phase, out, r):
    """One phase of one study in this process: its rows, or its counts."""
    import importlib, inspect
    from tests.studies.evidence.registry import registered
    record = next(s for s in registered() if s.slug == slug)
    seen = {"glm": 0, "closed": 0, "loop": 0}
    if mode == "count":
        from cleverly.learners import glm
        from cleverly.longitudinal import hazard
        hazard = importlib.import_module("cleverly.longitudinal.hazard")
        fit, closed, block = glm.GLM.fit, hazard._closed_scale, hazard._score_block
        def _fit(self, *a, **k): seen["glm"] += 1; return fit(self, *a, **k)
        def _closed(*a, **k): seen["closed"] += 1; return closed(*a, **k)
        def _block(*a, **k): seen["loop"] += 1; return block(*a, **k)
        glm.GLM.fit, hazard._closed_scale, hazard._score_block = _fit, _closed, _block
    start, note = time.time(), ""
    if phase == "primary":
        result = importlib.import_module(record.runner_module).draw_and_fit(replicates=r, n=record.n, n_jobs=1)
        frames = {"rows": result.rows}
        if getattr(result, "failures", None) is not None: frames["failures"] = result.failures
    else:
        make = getattr(importlib.import_module(record.properties_module), "generate_property_rows", None)
        if make is None: raise SystemExit("NO PROPERTY GENERATOR")
        names = inspect.signature(make).parameters
        cap = next((n for n in ("budget", "cap", "replicates") if n in names), None)
        given = {**({cap: r} if cap else {}), **({"n_jobs": 1} if "n_jobs" in names else {})}
        frames = {}
        if cap: result = make(**given)
        else: result, frames["loop"], note = capped(make, given, r)
        frames.update({f"part{i}": f for i, f in enumerate(result if isinstance(result, tuple) else (result,)) if hasattr(f, "to_csv")})
    if mode == "count":
        seen["loop"] -= seen["closed"]
    else:
        for name, frame in frames.items(): frame.to_csv(f"{out}.{name}.csv.gz", index=False, float_format="%.17g")
    Path(f"{out}.json").write_text(json.dumps({"slug": slug, "phase": phase, "replicates": r, "seconds": round(time.time() - start, 1), "note": note, **seen, "rows": {k: len(v) for k, v in frames.items()}}))


def drive(mode, code, out, jobs, r):
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONPATH=f"{code}/src:{code}", **{k: "1" for k in THREADS})
    def one(job):
        slug, phase = job; target = out / f"{slug}--{phase}"
        if Path(f"{target}.json").exists(): return
        try:
            p = subprocess.run([sys.executable, __file__, "child", mode, slug, phase, str(target), str(r)], env=env, cwd=code, capture_output=True, text=True, timeout=LIMIT)
        except subprocess.TimeoutExpired:
            print("TIMEOUT", slug, phase, flush=True); return
        if p.returncode: Path(f"{target}.failed.txt").write_text(p.stderr); print("FAILED", slug, phase, p.stderr.strip().splitlines()[-1][:200], flush=True)
        else: print("ok", Path(f"{target}.json").read_text(), flush=True)
    with ThreadPoolExecutor(JOBS) as pool: list(pool.map(one, jobs))
    print("DONE", flush=True)


def slugs(code):
    text = "from tests.studies.evidence.registry import registered as r; print(*[s.slug for s in r()])"
    env = dict(os.environ, PYTHONPATH=f"{code}/src:{code}")
    return subprocess.run([sys.executable, "-c", text], env=env, cwd=code, capture_output=True, text=True, check=True).stdout.split()


def compare(base, cand, report):
    import numpy as np, pandas as pd
    out = []
    for path in sorted(base.glob("*.json")):
        name = path.stem; row = {"phase": name, "flips": [], "worst": {}, "bitwise": True}
        files = sorted(base.glob(f"{name}.*.csv.gz"))
        if [f.name for f in files] != [f.name for f in sorted(cand.glob(f"{name}.*.csv.gz"))]: row["flips"].append("files differ or missing")
        for file in files:
            if not (cand / file.name).exists(): continue
            try: a, b = pd.read_csv(file, low_memory=False), pd.read_csv(cand / file.name, low_memory=False)
            except pd.errors.EmptyDataError: continue
            if list(a.columns) != list(b.columns) or len(a) != len(b): row["flips"].append(f"{file.name}: shape"); continue
            se = next((a[c].abs().to_numpy(float) for c in ("std_error", "se", "standard_error") if c in a and a[c].dtype.kind == "f"), np.zeros(len(a)))
            for c in a.columns:
                if any(w in c.lower() for w in ("seconds", "elapsed", "wall", "runtime", "time_s")): continue
                x, y = a[c], b[c]
                if x.dtype.kind != "f" or y.dtype.kind != "f":
                    if not x.equals(y): row["flips"].append(f"{file.name}:{c}: {int((x.astype(str) != y.astype(str)).sum())} rows")
                    continue
                x, y = x.to_numpy(), y.to_numpy()
                if (np.isnan(x) != np.isnan(y)).any(): row["flips"].append(f"{file.name}:{c}: missing pattern"); continue
                keep = np.isfinite(x) & np.isfinite(y)
                if (x[~keep & ~np.isnan(x)] != y[~keep & ~np.isnan(x)]).any(): row["flips"].append(f"{file.name}:{c}: infinities")
                gap = np.abs(x - y)[keep]
                if gap.size == 0 or gap.max() == 0: continue
                row["bitwise"] = False
                scale = np.maximum(np.maximum(np.abs(x), np.abs(y)), np.nan_to_num(se))[keep]
                worst = float(np.max(gap / np.where(scale > 0, scale, 1)))
                if worst > 1e-13: row["worst"][c] = max(worst, row["worst"].get(c, 0.0))
        row["agrees"] = not row["flips"] and all(v <= 1e-9 for v in row["worst"].values()); out.append(row)
        print("agrees" if row["agrees"] else "DIFFERS", name, "bitwise" if row["bitwise"] else row["worst"] or "<=1e-13", row["flips"][:5])
    report.write_text(json.dumps(out, indent=1)); print(sum(r["agrees"] for r in out), "of", len(out), "phases agree")


if __name__ == "__main__":
    mode, *rest = sys.argv[1:]
    if mode == "child": child(rest[0], rest[1], rest[2], rest[3], int(rest[4]))
    elif mode == "count": drive("count", rest[0], Path(rest[1]), [(s, p) for s in slugs(rest[0]) for p in PHASES], 1)
    elif mode == "plan":
        rows = [json.loads(p.read_text()) for p in sorted(Path(rest[0]).glob("*.json"))]
        plan = [[r["slug"], r["phase"]] for r in rows if r["glm"] or r["closed"]]
        control = [r["slug"] for r in rows if r["slug"].replace("-", "_") == "hazard_multinode"][:1]
        plan += [[s, "primary"] for s in control if [s, "primary"] not in plan]
        Path(rest[1]).write_text(json.dumps(plan)); print(len(rows), "phases counted,", len(plan), "to run")
    elif mode == "run": drive("run", rest[0], Path(rest[1]), json.loads(Path(rest[2]).read_text()), int(rest[3]) if len(rest) > 3 else 10)
    else: compare(Path(rest[0]), Path(rest[1]), Path(rest[2]))
