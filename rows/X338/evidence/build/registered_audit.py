"""One serial audit ledger for both frozen worktrees. Run from tmle, then base."""

import os

for key in ("OMP", "MKL", "OPENBLAS", "NUMEXPR", "BLIS", "VECLIB_MAXIMUM"):
    os.environ[key + "_NUM_THREADS"] = "1"
import argparse
import ast
from contextlib import ExitStack
from itertools import combinations, product
import copy
import hashlib
import inspect
import json
from pathlib import Path
import re
import sqlite3
import sys
from threading import Thread, Event
import time
from unittest.mock import patch
import warnings
import numpy as np
import pandas as pd
import cleverly
from cleverly.longitudinal import estimator, blip
from tests.studies.evidence.registry import registered
from tests.studies import long_horizon_primary as long_primary


def peak():
    if sys.platform == "win32":
        import ctypes

        buf = (ctypes.c_size_t * 12)()
        if not ctypes.windll.psapi.GetProcessMemoryInfo(
            ctypes.c_void_p(-1), buf, ctypes.sizeof(buf)
        ):
            raise OSError()
        return int(buf[1])
    import resource

    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
        1 if sys.platform == "darwin" else 1024
    )


ROOT = Path.cwd()
assert Path(cleverly.__file__).resolve().is_relative_to(ROOT / "src")
LIMIT = float(os.environ["X338_CAP_HOURS"]) * 3600
if not 60 < LIMIT <= 100 * 3600:
    raise ValueError("X338_CAP_HOURS")
FAMILIES = """blip_projection blip_projection_ladder projection_thin_cells replicate_thin_projections working_model_few_events hazard_msm hazard_multinode ltmle_msm lmtp_ltmle_msm longitudinal_sdr longitudinal_mtp stochastic_categorical_ltmle longitudinal_repeated_crossfit long_horizon_ltmle in_sample_design_width_longitudinal default_bands three""".split()
CHECK = re.compile(
    r"msm\s*=|MSM\(|['\"]msm['\"]|BlipProjection|msm_fit|_msm_estimates|truncated_cumulative_plugin|bound_ratio|omission_reach"
)
CANDIDATE = re.compile(
    "msm|projection|blip|ltmle|hazard|competing|rows_sdr|regimen_gap|survival|dose_spread|cost_12|average|loss_|^m_|law_m|duration"
)


def encode(x):
    if isinstance(x, np.generic):
        return x.item()
    if isinstance(x, np.ndarray):
        return x.tolist()
    return str(x)


def identity(job):
    """The stored form of a request. A function in a key prints its address, which is no identity."""
    return re.sub(r" at 0x[0-9a-fA-F]+", "", json.dumps(job, default=encode))


def inventory(records):
    """Follow local imports from both drivers, retaining every source hit for reconciliation."""
    cache = {}

    def scan(module):
        if module in cache:
            return cache[module]
        path = ROOT.joinpath(*module.split(".")).with_suffix(".py")
        if not path.exists():
            return [], []
        src = path.read_text(encoding="utf8")
        deps = []
        for node in ast.walk(ast.parse(src)):
            if (
                isinstance(node, ast.ImportFrom)
                and node.module
                and node.module.startswith("tests.")
            ):
                deps.extend([node.module, *[node.module + "." + s.name for s in node.names]])
            if isinstance(node, ast.Import):
                deps.extend(s.name for s in node.names if s.name.startswith("tests."))
        hits = [i for i, line in enumerate(src.splitlines(), 1) if CHECK.search(line)]
        cache[module] = hits, deps
        return hits, deps

    for record in records:
        stack = [record.runner_module, record.properties_module]
        seen = set()
        matches = {}
        while stack:
            mod = stack.pop()
            if mod in seen or not mod or mod == "tests.studies.evidence.registry":
                continue
            seen.add(mod)
            lines, deps = scan(mod)
            if lines and mod not in {
                "tests.studies.evidence.simultaneous",
                "tests.studies.evidence.descriptions",
            }:
                matches[mod] = lines
            stack.extend(deps)
        family = record.artifacts.name
        yield dict(
            family=family,
            slug=record.slug,
            primary=record.runner_module,
            properties=record.properties_module,
            seed=record.seed,
            policy=record.publication_policy,
            matches=matches,
            action="audit"
            if family in FAMILIES
            else "X54"
            if family == "few_cluster_longitudinal_msm"
            else "review"
            if matches
            else "no static call",
        )


def primary(record, key):
    driver = record.runner()
    if record.artifacts.name == "long_horizon_ltmle":
        table = {scenario.name: scenario for scenario in driver.SCENARIOS}
        return long_primary._fit_one(
            record, table, driver.ESTIMATOR, key, long_primary._draw(record, table, key)
        )
    if hasattr(driver, "PRIMARY") and hasattr(driver.PRIMARY, "fit"):
        return driver.PRIMARY.fit(key, driver.PRIMARY.draw(key))
    if hasattr(driver, "primary_rows"):
        return driver.primary_rows(*key[:2])
    result = driver._replicate(key, driver._draw(key))
    return result[-1] if isinstance(result, tuple) else result


def known(record, key):
    """Every retained history, including attempts that a gate would displace."""
    family = record.artifacts.name
    if family == "replicate_thin_projections":
        return 0.5**2 if key == "ltmle_jkn" else None
    if family == "projection_thin_cells":
        from tests.studies import projection_thin_cells_law as thin

        c = record.runner().CELLS[key]
        if c.law.censored:
            return None
        assert thin.TREATED == 0.4 and thin.VISITS == 4
        return 0.4 ** (4 if c.law.family == "hazard" else 2)
    if family == "working_model_few_events":
        driver = record.runner()
        if key in driver.THIN_CELLS:
            return 0.4**4
        law = driver.CELLS[key].law
        if law.family in ("confounded", "nodes", "hazard", "causes"):
            return None
        if law.family == "visits":
            return 0.4**4
        return 0.25
    return None


def applicable(name, key):
    if name == "replicate_thin_projections":
        return key == "ltmle_jkn"
    if name == "projection_thin_cells":
        return bool(re.search("ltmle|hazard|competing|blip|rows_sdr|regimen_gap", key))
    if name == "longitudinal_repeated_crossfit":
        return key in ("law_m", "calibration_m", "band_m")
    if name == "working_model_few_events":
        return bool(
            re.match(
                "blip|ltmle|survival|hazard|sdr|competing|dose_spread|cost_12|average|loss_", key
            )
        )
    if name == "hazard_multinode":
        return key.startswith("msm")
    return bool(CANDIDATE.search(key))


def third_visit(index):
    from scipy.special import expit
    from cleverly.msm import MSM
    from cleverly.learners import GLM

    n = 4000
    rng = np.random.default_rng([4402, 25, n, index])
    w = rng.normal(size=n)
    l = (rng.random(n) < expit(0.4 * w)).astype(int)
    a = np.zeros(n, int)
    count = np.zeros(n)
    frame = {"W": w}
    for j in range(1, 4):
        frame[f"L{j}"] = l
        a = frame[f"A{j}"] = (
            rng.random(n) < expit(-0.2 - 2.5 / 2 + 0.4 * w + 0.4 * l + 2.5 * a)
        ).astype(int)
        count += a
        probability = expit(-1 + 0.5 * w + 0.6 * l + 0.3 * count)
        l = (rng.random(n) < expit(0.4 * w + 0.5 * l - 0.5 * a)).astype(int)
    frame["Y"] = (rng.random(n) < probability).astype(int)
    plans = {"p" + "".join(map(str, levels)): levels for levels in product((0, 1), repeat=3)}

    def design(label, h, base):
        return np.column_stack([np.ones(len(base)), np.full(len(base), sum(plans[label])), base.W])

    result = []
    for bound in ("auto", (1e-6, 1.0)):
        fit = estimator.LTMLE(
            plans,
            reference=None,
            msm=MSM(design=design, terms=("1", "dose", "W"), design_kind="known"),
            g_bounds=bound,
            n_folds=1,
            outcome_learner=GLM(),
            treatment_learner=GLM(),
            pseudo_learner=GLM(),
            simultaneous=False,
            random_state=1,
        ).fit(
            pd.DataFrame(frame),
            outcome="Y",
            treatment=["A1", "A2", "A3"],
            baseline=["W"],
            time_varying=[["L1"], ["L2"], ["L3"]],
        )
        result.append(
            {k: [v.psi, v.plugin_interval, v.inference] for k, v in fit.estimates.items()}
        )
    return result


def companions(result):
    """Run matching plans without a projection. No sparse-weight-only exemptions."""
    if len(result.msm_fits) != 1 or result.n_repeats != 1:
        return {"unresolved": "multiple causes or draws"}
    model = result.msm_fits[0]
    draw = result.repeats[0]
    subject = copy.copy(result.estimator)
    subject.msm = None
    subject.reference = draw.replay_recipe.plans[0].label
    original = subject.refit(result.data, frozen_folds=[draw.folds], frozen_seeds=[draw.seed])
    if original.config.g_bounds != result.config.g_bounds:
        raise ValueError("bounds")
    names = {
        cell: name
        for name, cell in original.parameter_index.items()
        if name.startswith("ey_regimen[")
    }
    labels = [
        names[cell.label, model.cause, fit.horizon]
        for cell, fit in zip(model.model.cells, model.fits, strict=True)
    ]
    loads = model.model.weighted_design @ np.linalg.inv(model.projection.jacobian).T
    out = {}
    for j, name in enumerate(result.estimates):
        use = abs(loads[:, :, j])
        keys = [labels[k] for k in np.flatnonzero(use.max(0) >= 1e-9 * use.max())]
        readings = {k: original[k] for k in keys}
        for a, b in combinations(keys, 2):
            readings[a + " - " + b] = original.contrast(
                lambda v: v[0] - v[1], [a, b], gradient=lambda v: np.array([1.0, -1.0])
            )
        out[name] = {k: [v.bound_ratio, v.omission_reach, v.inference] for k, v in readings.items()}
    return out


def jobs(record):
    name = record.artifacts.name
    prop = record.properties()
    all_jobs = []
    for scenario in record.scenarios:
        if name in (
            "default_bands",
            "longitudinal_sdr",
            "longitudinal_mtp",
            "stochastic_categorical_ltmle",
            "in_sample_design_width_longitudinal",
        ):
            continue
        if name in (
            "long_horizon_ltmle",
            "hazard_multinode",
            "replicate_thin_projections",
            "projection_thin_cells",
            "longitudinal_repeated_crossfit",
        ) and not applicable(name, scenario):
            continue
        for i in range(record.replicates_of(record.implementation, scenario)):
            all_jobs.append((i, "primary", (scenario, i, record.n_of(scenario))))
    if name.startswith("blip"):
        from tests.studies import blip_projection as driver

        def blip_fits(key):
            name, rep, budget, stage = key
            readers = prop.PLAN.readers_of(name, stage)
            return any(not driver.FITS[r.fit].structural or r.kind == "paired" for r in readers)

        keys = [k for k in prop.PLAN.payloads() if blip_fits(k)]
        run = lambda k: prop.PLAN.fit_drawn(k, prop.PLAN.draw(k))
    elif name == "long_horizon_ltmle":
        m = prop.shared
        keys = [
            k
            for family in m.FAMILIES
            if family in prop.REPLICATES
            for k in m.keys(prop.TAG, family, prop.REPLICATES)
            if "msm" in str(k)
        ]
        run = lambda k: m.fit_key(k, m.draw(k))
    elif name == "longitudinal_repeated_crossfit":
        keys = [k for group in prop.plan().values() for k in group if applicable(name, k[0])]
        run = lambda k: prop.fit_rows(k, prop.draw(k))
    elif name in (
        "working_model_few_events",
        "replicate_thin_projections",
        "projection_thin_cells",
    ):
        keys = [k for k in prop.payloads() if applicable(name, k[0])]
        run = lambda k: prop._fit(k, prop._draw(k))
    elif name.startswith("hazard"):
        keys = prop._payloads(prop.FIT_SETS, None)
        run = lambda k: prop._fit_key(k, prop._draw(k))
    else:
        if name in ("ltmle_msm", "default_bands"):
            keys = prop._payloads()
        elif hasattr(prop, "payloads"):
            keys = prop.payloads()
        else:
            keys = prop._payloads(None)
        fn = getattr(prop, "_run", None) or prop._fit_replication
        run = lambda k: fn(k, prop._draw(k))
    for k in keys:
        if name in (
            "longitudinal_sdr",
            "longitudinal_mtp",
            "stochastic_categorical_ltmle",
            "default_bands",
            "in_sample_design_width_longitudinal",
            "hazard_multinode",
        ):
            if name == "default_bands" and k[0][0] != "longitudinal_msm":
                continue
            if "msm" not in str(k) and not any(
                "msm" in str(v) for v in getattr(prop, "_cells_of", lambda _: [])(k)
            ):
                continue
        if name == "ltmle_msm":
            i = prop.payload_replicate(k)
        elif name == "long_horizon_ltmle":
            i = k[2]
        elif name.startswith("blip"):
            i = k[1]
        else:
            i = prop._replicate_of(k) if hasattr(prop, "_replicate_of") else prop.replicate_of(k)
        all_jobs.append((int(i), "property", k))
    # Combine proofs at the upstream fit-set level before streaming any IDs.
    if name in ("working_model_few_events", "replicate_thin_projections", "projection_thin_cells"):
        proofs = {label: known(record, label) for label in {job[2][0] for job in all_jobs}}
        for label, floor in proofs.items():
            if floor is not None:
                assert floor > 0.01
                print(name, label, "known floor", floor, "upper 1", flush=True)
        all_jobs = [job for job in all_jobs if proofs[job[2][0]] is None]
    if name == "long_horizon_ltmle":
        from tests import long_horizon_design as horizon
        from tests.studies import long_horizon_common as common

        floors = {}
        for scenario in record.runner().SCENARIOS:
            if not scenario.msm:
                continue
            assert scenario.m == 2
            for label in scenario.plans:
                floors[label] = horizon.support_minimum(scenario.K, 2, label, scenario.law)
        for fit_set in m.fit_sets(prop.TAG):
            if "msm" not in fit_set.name:
                continue
            for arm in fit_set.arms:
                config = arm.config
                assert config.msm and set(config.node_mechanisms().values()) == {"known"}
                for j in range(config.K + 1):
                    label = f"dur{j}"
                    floors[label] = min(
                        floors[label], horizon.support_minimum(config.K, 2, label, config.law)
                    )
        assert (
            common.G_BOUNDS == (1e-8, 1.0)
            and len(floors) == 6
            and all(horizon.SUPPORT_FLOOR <= v <= 1 for v in floors.values())
        )
        print("long horizon support", floors, len(all_jobs), "requests cleared", flush=True)
        all_jobs = []
    all_jobs.sort(key=lambda job: job[0])

    def execute(job):
        return primary(record, job[2]) if job[1] == "primary" else run(job[2])

    if name.startswith("blip"):
        execute.prop = prop
        execute.driver = driver
        execute.scenes = prop.PLAN.scenes()
    return all_jobs, execute


class Screened(BaseException):
    pass


def trace(job, run, screen, ordinary=False):
    records = []
    fits = []
    node_index = None
    split_seed = None

    def nodes(self, *args, **kwargs):
        # Use the production preflight, fitted prefix, and exactly its inputs at the handoff.
        caller = sys._getframe(1).f_locals
        data = caller["prepared"]
        retention = caller["retention"]
        if retention is not None:
            raw = np.cumprod(retention.factors, axis=1)
            for j in range(raw.shape[1]):
                mask = data.uncensored_through(j + 1) & data.event_free_through(j)
                measure(raw[:, j], retention.cumulative[:, j], mask, prefix=j + 1)
        nonlocal node_index
        for node, phi, weight in zip(
            caller["nodes"], caller["phis"], caller["node_weights"], strict=True
        ):
            node_index = node.time
            rows = blip._rows_at(data, node_index)
            ones = np.ones(rows.sum())
            pre = retention is not None and node_index in caller["prefixed"]
            pair = (
                (
                    np.prod(retention.factors[rows, : node_index - 1], axis=1),
                    retention.through(node_index - 1)[rows],
                )
                if pre
                else (ones, ones)
            )
            params = [
                data,
                node,
                caller["references"],
                phi,
                weight * (1 / pair[1]),
                caller["folds"],
                caller["fit_seed"],
                caller["q_bounds"],
            ]
            if len(inspect.signature(original_node).parameters) == 10:
                params.append(pair)
            try:
                original_node(self, *params)
            except Screened:
                continue
            raise RuntimeError("unscreened node")
        raise Screened

    original_node = blip.BlipProjection._fit_node
    original_draw = estimator._SequentialEstimator._fit_draw

    def split(self, prepared, plans, folds, seed, **options):
        nonlocal split_seed
        split_seed = seed
        if not screen or not getattr(self, "repeats", 1) or self.repeats == 1:
            return original_draw(self, prepared, plans, folds, seed, **options)
        scope = sys._getframe(1).f_locals
        for (folds, seed), plans in zip(scope["draws"], scope["draw_plans"], strict=True):
            split_seed = seed
            try:
                original_draw(
                    self, prepared, plans, folds, seed, **(options | {"learner_seed": seed})
                )
            except Screened:
                continue
            raise RuntimeError("unscreened repeat")
        raise Screened

    def measure(raw, bounded, mask, **info):
        r = raw[mask]
        records.append(
            dict(
                **info,
                minimum=float(r.min()) if len(r) else None,
                zeros=int((r == 0).sum()),
                n=len(r),
                changed=int((r != bounded[mask]).sum()),
                missing=int((~np.isfinite(r)).sum()),
            )
        )

    def intercept(fn):
        def wrapper(*a, **kw):
            args = inspect.signature(fn).bind(*a, **kw).arguments
            if args.get("msm") is not None:
                data = args["data"]
                for plan in args["plans"]:
                    raw, b = args["mechanism"].cumulative_with_unbounded(
                        data, plan, args["g_bounds"]
                    )
                    for h in args["horizons"]:
                        for j in range(h):
                            mask = data.following(plan.values, j + 1)
                            measure(
                                raw[:, j],
                                b[:, j],
                                mask,
                                split=split_seed,
                                node=node_index,
                                plan=plan.label,
                                horizon=h,
                                step=j + 1,
                                lower=args["g_bounds"][0],
                                upper=args["g_bounds"][1],
                            )
                if screen and records:
                    raise Screened
            return fn(*a, **kw)

        return wrapper

    def save(fn):
        def wrapper(*a, **kw):
            res = fn(*a, **kw)
            if getattr(res, "msm", None) is not None or hasattr(res, "node_fits"):
                if hasattr(res, "retention") and res.retention is not None:
                    raw = np.cumprod(res.retention.factors, axis=1)
                    for j in range(raw.shape[1]):
                        mask = res.data.uncensored_through(j + 1) & res.data.event_free_through(j)
                        measure(raw[:, j], res.retention.cumulative[:, j], mask, prefix=j + 1)
                matched = None
                if (
                    ordinary
                    and getattr(res, "msm", None) is not None
                    and any(
                        e.inference == "truncated_cumulative_plugin" for e in res.estimates.values()
                    )
                ):
                    try:
                        matched = companions(res)
                    except Exception as exc:
                        matched = {"unresolved": str(exc)}
                fits.append(
                    dict(
                        matched=matched,
                        terms={
                            n: dict(
                                value=e.psi,
                                status=e.inference,
                                label=e.support.label,
                                public=e.supplies_inference,
                                lohi=e.ci if e.supplies_inference else None,
                                ratio=e.bound_ratio,
                                reach=e.omission_reach,
                            )
                            for n, e in res.estimates.items()
                        },
                        bands=None if res.simultaneous is None else res.simultaneous.bands,
                    )
                )
            return res

        return wrapper

    rows = None
    error = None
    with ExitStack() as stack, warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        stack.enter_context(patch.object(estimator._SequentialEstimator, "_fit_draw", split))
        if screen:
            stack.enter_context(patch.object(blip.BlipProjection, "_fit_node", nodes))
        for attr in ("_run_recursion", "_run_hazard"):
            stack.enter_context(patch.object(estimator, attr, intercept(getattr(estimator, attr))))
        for cls in (estimator._SequentialEstimator, blip.BlipProjection):
            stack.enter_context(patch.object(cls, "fit", save(cls.fit)))
        try:
            if screen and job[1] == "property" and job[2][0] in getattr(run, "scenes", ()):
                prop = run.prop
                key = job[2]
                frame = prop.PLAN.draw(key)
                name, rep, _, stage = key
                scene = run.driver.SCENES[name]
                readers = prop.PLAN.readers_of(name, stage)
                names = dict.fromkeys(r.fit for r in readers)
                if any(r.kind == "paired" for r in readers):
                    names.update(
                        dict.fromkeys(
                            [next(k for k in scene.fits if not run.driver.FITS[k].structural)]
                        )
                    )
                for k in names:
                    if run.driver.FITS[k].structural:
                        continue
                    try:
                        run.driver.run_fit(
                            run.driver.FITS[k],
                            scene.law,
                            frame,
                            run.driver.fit_seed(name, rep, stage, prop.PLAN.record),
                        )
                    except Screened:
                        continue
                    raise RuntimeError("unscreened blip fit")
            else:
                rows = run(job)
        except Screened:
            pass
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
    if not records and not error:
        error = "unresolved zero-call trace"
    if any(r["missing"] for r in records):
        error = "incomplete mechanism"
    return dict(
        job=job,
        records=records,
        fits=fits,
        rows=rows,
        error=error,
        warnings=[str(w.message) for w in caught],
        clip=any(r["changed"] or r["zeros"] for r in records),
    )


def aggregate(record):
    path = record.artifact("property-replicates.parquet")
    paths = (
        [path] if path.is_file() else sorted(path.parent.glob("property-replicates.part-*.parquet"))
    )
    if not paths:
        return {"unresolved": path.name}
    rows = pd.read_parquet(paths)
    result = {"properties": record.properties().summarize_properties(rows).to_dict("records")}
    driver = record.runner()
    if record.artifacts.name in (
        "working_model_few_events",
        "projection_thin_cells",
        "replicate_thin_projections",
    ) and hasattr(driver, "gate_table"):
        result["gates"] = driver.gate_table(rows).to_dict("records")
    return result


def delta(db, folder):
    """Read both attempt streams, including any displacement."""
    from collections import Counter, defaultdict

    terms = defaultdict(Counter)
    totals = defaultdict(Counter)
    changes = defaultdict(list)
    samples = defaultdict(dict)
    for (
        family,
        number,
        cdata,
        bdata,
    ) in db.execute("""SELECT c.family,c.number,c.data,b.data FROM jobs c
        LEFT JOIN jobs b ON c.family=b.family AND c.number=b.number AND b.side='base'
        WHERE c.side='change' ORDER BY c.family,c.number"""):
        c = json.loads(cdata)
        t = totals[family]
        t["screened"] += 1
        t["clip"] += int(c["clip"])
        t["mechanism_only"] += int(c.get("mechanism_only", False))
        if c.get("screen_error"):
            t["fallback"] += 1
        if c["error"]:
            t["unresolved"] += 1
        if bdata is None and c["clip"]:
            t["awaiting_pair"] += 1
            continue
        b = json.loads(bdata) if bdata else c
        if (
            family == "working_model_few_events"
            and c["job"][1] == "property"
            and c["job"][2][0].startswith("loss_")
        ):
            for side, payload in (("base", b), ("change", c)):
                for row in payload["rows"] or []:
                    if isinstance(row, dict) and "withheld" in row:
                        samples[side, row["cell"]][int(row["replicate"])] = row["withheld"]
        if bdata:
            t["paired"] += 1

            def prop_rows(d):
                rows = d["rows"]
                if not isinstance(rows, list):
                    return {}
                return {
                    (r.get("property"), r.get("cell"), r.get("parameter")): r
                    for r in rows
                    if isinstance(r, dict)
                }

            before, after = prop_rows(b), prop_rows(c)
            if before.keys() != after.keys():
                t["membership_changed"] += 1
            for k in before.keys() & after.keys():
                for field in (
                    "covered",
                    "coverage",
                    "hit",
                    "withheld",
                    "fit_attempts",
                    "withheld_before",
                    "lost_withheld_before",
                ):
                    v, w = before[k].get(field), after[k].get(field)
                    if isinstance(v, (float, int)) and isinstance(w, (float, int)):
                        t[field + "_denominator"] += 1
                        t[field + "_lost"] += max(0, v - w)
                        t[field + "_gained"] += max(0, w - v)
            if b["error"]:
                t["unresolved"] += 1
            for key, same in b["comparison"].items():
                if not same:
                    t[key + "_changed"] += 1
            if not b["comparison"]["rows"]:
                changes[family].append(number)
                t["unresolved_verdict"] += 1
        if len(c["fits"]) != len(b["fits"]):
            t["displaced"] += 1
        if not (family == "three" or "loss_confounded" in str(c["job"])):
            continue
        for attempt, old in enumerate(b["fits"]):
            if family == "three" and attempt:
                break
            if attempt >= len(c["fits"]):
                t["unmatched"] += 1
                continue
            new = c["fits"][attempt]
            for name, orig in old["terms"].items():
                now = new["terms"][name]
                if orig["value"] != now["value"]:
                    t["unmatched"] += 1
                    continue
                for part in ["all", "first"] if attempt == 0 else ["all"]:
                    for kind, before, after in [
                        ("interval", orig["public"], now["public"]),
                        ("support", orig["label"] == "supported", now["label"] == "supported"),
                    ]:
                        row = terms["/".join([family, part, kind, name])]
                        row["eligible"] += int(before)
                        row["gained"] += int(not before and after)
                        if before and not after:
                            row["gross"] += 1
                            matched = (new["matched"] or {}).get(name)
                            if matched is None:
                                row["unresolved"] += 1
                            else:
                                shared = any(
                                    status == "truncated_cumulative_plugin"
                                    and r is not None
                                    and r < 0.95
                                    and h >= 0.65
                                    for r, h, status in matched.values()
                                )
                                row["shared" if shared else "chargeable"] += 1
                            if (
                                kind == "interval"
                                and family == "working_model_few_events"
                                and name in ("msm_regimen[V]", "msm_regimen[d]")
                            ):
                                lo, hi = orig["lohi"]
                                row["hits_lost"] += int(lo <= 0 <= hi)
    counts = defaultdict(Counter)
    for key, row in terms.items():
        counts[key.rsplit("/", 1)[0]].update(row)
        row["gross_review"] = 100 * row["gross"] > row["eligible"]
    for row in counts.values():
        row["stop"] = (
            100 * row["chargeable"] > row["eligible"]
            if row["eligible"] and not row["unresolved"]
            else None
        )
    from tests.studies import working_model_few_events as few

    few_gates = {}
    for label, cell in few.CELLS.items():
        if cell.loss_limit is None or label == "loss_terms":
            continue
        for target in cell.targets:
            name = few.property_cell(label, target, few.TODAY)
            for side in ("base", "change"):
                readings = samples[side, name]
                ids = sorted(readings)
                ready = ids == list(range(few.LOSS_SAMPLE))
                gate = (
                    few._share_gate(
                        "loss",
                        name,
                        [readings[j] for j in ids],
                        few.LOSS_SAMPLE,
                        (0.0, cell.loss_limit),
                    )
                    if ready
                    else None
                )
                few_gates[side + "/" + name] = {
                    "n": len(ids),
                    "unresolved": not ready,
                    "gate": dict(zip(few.GATE_COLUMNS, gate, strict=True)) if ready else None,
                }
    out = dict(
        totals=totals,
        changed_row_ids=changes,
        terms=terms,
        designs=counts,
        few_event_gates=few_gates,
    )
    (folder / "delta.json").write_text(
        json.dumps(out, indent=1, default=encode), encoding="utf8", newline="\n"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--side", choices=["base", "change"], required=True)
    parser.add_argument("--family", choices=FAMILIES, action="append")
    parser.add_argument("--start", type=int, default=0, help="first draw number within each design")
    parser.add_argument(
        "--stop", type=int, help="exclusive ledger index in each family for smoke checks"
    )
    parser.add_argument("--history", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    side = args.side
    if (side == "change") != hasattr(estimator, "_coefficient_reading"):
        raise ValueError("check PYTHONPATH for this side")
    if (args.output / "over-budget.txt").exists():
        sys.exit("projected cost exceeds cap")
    db = sqlite3.connect(args.output / "ledger.sqlite")
    db.executescript(
        "CREATE TABLE IF NOT EXISTS jobs(family,number,side,seconds,data,PRIMARY KEY(family,number,side)); CREATE TABLE IF NOT EXISTS costs(id INTEGER PRIMARY KEY,seconds REAL); CREATE TABLE IF NOT EXISTS versions(side PRIMARY KEY,digest);"
    )
    spent = db.execute("SELECT coalesce(sum(seconds),0) FROM costs").fetchone()[0]
    if spent >= LIMIT - 60:
        sys.exit("CPU limit")
    ident = db.execute("INSERT INTO costs(seconds) VALUES(0)").lastrowid
    db.commit()
    stop = Event()

    def meter():
        conn = sqlite3.connect(args.output / "ledger.sqlite")
        while True:
            used = time.process_time()
            conn.execute("UPDATE costs SET seconds=? WHERE id=?", (used, ident))
            conn.commit()
            if used + spent >= LIMIT - 60:
                os._exit(3)
            if stop.wait(0.5):
                return

    Thread(target=meter, daemon=True).start()
    failed = []
    try:
        hashed = hashlib.sha256()
        for path in [
            Path(__file__),
            *sorted(Path("src/cleverly").rglob("*.py")),
            *sorted(Path("tests/studies").rglob("*.py")),
        ]:
            hashed.update(path.read_bytes())
        digest = hashed.hexdigest()
        db.execute("INSERT OR IGNORE INTO versions VALUES(?,?)", (side, digest))
        db.commit()
        if db.execute("SELECT digest FROM versions WHERE side=?", (side,)).fetchone()[0] != digest:
            sys.exit("source changed")
        records = registered()
        info = list(inventory(records))
        (args.output / f"{side}.json").write_text(
            json.dumps(info, indent=1), encoding="utf8", newline="\n"
        )
        assert not any(row["seed"] == 338903 for row in info)
        table = {r.artifacts.name: r for r in records}
        print(
            "registrations",
            len(info),
            "static review",
            sum(i["action"] == "review" for i in info),
            flush=True,
        )
        for family in args.family or FAMILIES:
            try:
                record = table.get(family)
                if args.history and record is not None:
                    try:
                        history = aggregate(record)
                    except Exception as exc:
                        history = {"unresolved": str(exc)[:200]}
                    if "unresolved" in history:
                        print("unresolved historical", family, history, flush=True)
                    (args.output / f"{side}-{family}-historical.json").write_text(
                        json.dumps(history, default=encode), encoding="utf8"
                    )
                if family == "three":
                    items = [(i, "review", i) for i in range(410)]
                    run = lambda job: third_visit(job[0])
                else:
                    items, run = jobs(record)
                print(family, len(items), "jobs", flush=True)
                (args.output / f"{side}-{family}-requested.json").write_text(
                    json.dumps(
                        dict(
                            requested=len(items),
                            id_range=[0, len(items)],
                            seed=record.seed if record else 4402,
                        )
                    ),
                    encoding="utf8",
                )
                if not items and family in ("replicate_thin_projections", "long_horizon_ltmle"):
                    continue
                if not items:
                    raise ValueError("empty family")
                elapsed, finished = db.execute(
                    "SELECT coalesce(sum(seconds),0),count(*) FROM jobs WHERE family=? AND side=?",
                    (family, side),
                ).fetchone()
                paired = db.execute(
                    "SELECT count(*) FROM jobs WHERE family=? AND side=? AND data like ?",
                    (family, side, '%"clip": true%'),
                ).fetchone()[0]
                for number, job in enumerate(items):
                    if args.stop is not None and number >= args.stop:
                        break
                    if job[0] < args.start:
                        if (
                            side == "change"
                            and not db.execute(
                                "SELECT 1 FROM jobs WHERE family=? AND number=? AND side=?",
                                (family, number, side),
                            ).fetchone()
                        ):
                            raise ValueError("missing earlier checkpoint")
                        continue
                    if db.execute(
                        "SELECT 1 FROM jobs WHERE family=? AND number=? AND side=?",
                        (family, number, side),
                    ).fetchone():
                        continue
                    other = db.execute(
                        "SELECT data FROM jobs WHERE family=? AND number=? AND side=?",
                        (family, number, "change" if side == "base" else "base"),
                    ).fetchone()
                    if side == "base" and other is None:
                        raise ValueError("missing changed-side screen")
                    if other and not json.loads(other[0])["clip"]:
                        continue
                    start = time.process_time()
                    simple = family not in (
                        "working_model_few_events",
                        "projection_thin_cells",
                        "replicate_thin_projections",
                        "three",
                    )
                    if family.startswith("hazard") and job[1] == "property":
                        prop = record.properties()
                        simple = job[2][0][0] not in (
                            prop.DIFFERENCE_FAMILY,
                            getattr(prop, "ONE_STEP_FAMILY", None),
                        )
                    if side == "base":
                        simple = False
                    result = trace(
                        job, run, simple, family == "three" or "loss_confounded" in str(job)
                    )
                    if simple and (result["clip"] or result["error"]):
                        issue = result["error"]
                        result = trace(job, run, False)
                        if issue:
                            result["screen_error"] = issue
                    result["seed"] = 4402 if record is None else record.seed
                    result["mechanism_only"] = (
                        simple and not result["clip"] and not result.get("screen_error")
                    )
                    if other:
                        prior = json.loads(other[0])
                        if identity(prior["job"]) != identity(job):
                            raise ValueError("unmatched IDs")
                        result["comparison"] = {
                            k: json.dumps(prior[k], sort_keys=True)
                            == json.dumps(result[k], sort_keys=True, default=encode)
                            for k in ("records", "rows", "warnings", "fits")
                        }
                    seconds = time.process_time() - start
                    elapsed += seconds
                    finished += 1
                    paired += int(result["clip"])
                    db.execute(
                        "INSERT INTO jobs VALUES(?,?,?,?,?)",
                        (family, number, side, seconds, json.dumps(result, default=encode)),
                    )
                    db.commit()
                    if result.get("screen_error"):
                        print("screen fallback", family, number, result["screen_error"], flush=True)
                    if result["error"]:
                        print("unresolved", family, number, result["error"], flush=True)
                    if number + 1 >= min(200, len(items)) and side == "change":
                        avg = elapsed / finished
                        reserve = avg * paired * len(items) / (number + 1)
                        price = (
                            spent + time.process_time() + avg * (len(items) - number - 1) + reserve
                        )
                        if number == 199 or number + 1 == len(items) or price >= LIMIT:
                            print(
                                family,
                                "through",
                                number,
                                "projected CPU hours",
                                price / 3600,
                                flush=True,
                            )
                        if price >= LIMIT:
                            (args.output / "over-budget.txt").write_text(
                                f"{family} through {number} at {price / 3600} projected hours",
                                encoding="utf8",
                            )
                            sys.exit("projected cost exceeds cap")
            except Exception as exc:
                print("unresolved", family, type(exc).__name__, str(exc)[:240], flush=True)
                failed.append(family)
    finally:
        delta(db, args.output)
        stop.set()
        db.execute("UPDATE costs SET seconds=? WHERE id=?", (time.process_time(), ident))
        db.commit()
        print("total CPU hours", (spent + time.process_time()) / 3600, "peak bytes", peak())
    if failed:
        sys.exit("families left open: " + " ".join(failed))


if __name__ == "__main__":
    main()
