"""X199. Run from the reviewed library root. No fitting or outcome analysis."""

from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
CAN = ROOT / "tests/canonical"
BASE = "fbfcb13694e"


def require(condition, *detail):
    if not condition:
        raise ValueError(detail)


@dataclass(frozen=True)
class Unit:
    source: str
    key: str
    law: str
    n: int
    count: int
    # (folds, repeats, stratification), once per distinct assignment plan
    plans: tuple = ()
    band: str = ""
    c: float = 0.0
    start: int = 0


def six():
    from tests.studies import snmm_cell_floor as floor
    from tests.studies import snmm_few_folds as few

    root = CAN / "snmm_cell_floor"
    tune = pd.read_csv(root / "tune/tune_draws.csv.gz", float_precision="round_trip")
    groups = tune.groupby(["law", "n", "c"])
    expected = {
        (law, n, float(c))
        for law, spec in floor.LAWS.items()
        for n in floor.RECORDS
        for c in spec.grid(n)
    }
    require(set(groups.groups) == expected, "tuning grid")
    for key, g in groups:
        require(sorted(g.draw) == list(range(floor.TUNE_DRAWS)), key)
        yield Unit("tune", "grid", key[0], int(key[1]), len(g), c=float(key[2]))
    for law in floor.LAWS:
        yield Unit(
            "floor",
            "design",
            law,
            floor.THICK_N,
            floor.THICK_DRAWS,
            ((2, 1, False),),
            "thick",
            floor.thick_value(law),
        )
    stages = {
        "pilot": "pilot",
        "pilot/extension": "pilot_extension",
        "primary": "primary",
        "primary/topup": "topup",
        "primary/confirm/product_n500": "boundary_confirm",
    }
    require(
        {p.parent.relative_to(root).as_posix() for p in root.rglob("units.csv")}
        == set(stages),
        "stages",
    )
    for path, stage in stages.items():
        directory = root / path
        filenames = set()
        for u in pd.read_csv(
            directory / "units.csv", float_precision="round_trip"
        ).itertuples():
            require(u.draws % floor.CHUNK_DRAWS == 0, stage)
            filenames.update(
                f"{stage}_{u.law}_n{u.n}_{u.band}_{i:05d}.csv.gz"
                for i in range(u.draws // floor.CHUNK_DRAWS)
            )
            # Superset on extension and top-up, incl every learner.
            plans = tuple(
                (k, 1, False) for k in ((2, 10) if path.startswith("pilot") else (10,))
            )
            yield Unit("floor", stage, u.law, u.n, u.draws, plans, u.band, u.c)
        require(
            filenames == {p.name for p in (directory / "chunks").glob("*.csv.gz")},
            stage,
            "chunks",
        )
    settings = pd.read_csv(root / "tune/tuning.csv").set_index(["law", "n", "band"])
    for stage, draws, attempts, summary in [
        ("pilot", 23520, 282240, "sizing"),
        ("primary", 402400, 2810000, "decision"),
    ]:
        directory = CAN / "snmm_few_folds" / stage
        records = pd.read_csv(directory / "refusals.csv")
        require(records["count"].sum() == attempts, stage)
        total = 0
        for (law, n, band), g in records.groupby(["law", "n", "gen_band"]):
            count = int(g.draws.iloc[0])
            require(
                g.draws.eq(count).all()
                and g.groupby("arm")["count"].sum().eq(count).all(),
                law,
                n,
                band,
            )
            arms = [few.ARM[a] for a in g.arm.unique()]
            plans = tuple(sorted({(a.n_folds, a.repeats, a.stratified) for a in arms}))
            total += count
            yield Unit(
                "few",
                stage,
                law,
                int(n),
                count,
                plans,
                band,
                float(settings.loc[(law, n, band), "c"]),
            )
        meta = json.loads((directory / f"{summary}.json").read_text())
        chunks = [
            v["chunks"] for v in meta.values() if isinstance(v, dict) and "chunks" in v
        ]
        require(
            total == draws and chunks == [draws // floor.CHUNK_DRAWS],
            stage,
            total,
            chunks,
        )


def structural():
    from tests.studies import blip_projection as bp
    from tests.studies import canonical_structural_nested_mean as base
    from tests.studies import structural_nested_mean_properties as prop
    from tests.studies import structural_nested_mean_repeated as rep
    from tests.studies import structural_nested_mean_repeated_properties as rprop
    from tests.studies import structural_nested_mean_repeated_run as pilot

    for source, study, properties, d in [
        ("base", base, prop, "structural_nested_mean_study"),
        ("repeat", rep, rprop, "structural_nested_mean_repeated"),
    ]:
        root = CAN / d
        primary = pd.read_parquet(
            root / "replicates.parquet", columns=["scenario", "replicate", "n"]
        )
        require(set(primary.scenario) == set(study.SCENARIOS), source)
        for key, rows in primary.groupby("scenario"):
            setup = study.SETUP_OF[key]
            require(
                rows.n.eq(study.PRIMARY_N).all()
                and set(rows.replicate) == set(range(study.PRIMARY_REPLICATES)),
                key,
            )
            plans = (
                ((rep.OUTER_FOLDS, rep.REPEATS, False),)
                if study is rep
                else ((base.FOLDS.get(setup, 10), 1, False),)
            )
            yield Unit(
                source,
                "primary/" + key,
                setup,
                study.PRIMARY_N,
                study.PRIMARY_REPLICATES,
                plans,
            )
            if setup == "K":
                yield Unit(
                    source,
                    "primary/" + key,
                    setup,
                    study.PRIMARY_N,
                    1500,
                    plans,
                    start=5000,
                )
        keys = [
            "property",
            "cell",
            "requested_replicates",
            "failed_replicates",
            "replicate",
        ]
        rows = pd.read_parquet(root / "property-replicates.parquet", columns=keys)
        groups = rows.groupby(["property", "cell"])
        counts = groups.agg(
            requested=("requested_replicates", "first"),
            failed=("failed_replicates", "first"),
            size=("replicate", "size"),
            distinct=("replicate", "nunique"),
            lo=("replicate", "min"),
            hi=("replicate", "max"),
        )
        for key, spec in properties.FIT_SETS.items():
            for label in properties.FIT_SET_CELLS[key]:
                a = counts.loc[tuple(label.split("/", 1))]
                require(
                    a.requested == spec.replicates == a["size"] + a.failed
                    and a["size"] == a.distinct
                    and 0 <= a.lo <= a.hi < a.requested,
                    key,
                    label,
                )
            plans = (
                (
                    spec.folds or base.FOLDS.get(spec.setup, 10),
                    getattr(spec, "repeats", 1),
                    False,
                ),
            )
            yield Unit(source, key, spec.setup, spec.n, spec.replicates, plans)
    readings = pd.read_csv(
        CAN / "structural_nested_mean_repeated/pilot/readings.csv.gz",
        usecols=["pilot", "setup", "arm", "draw"],
    )
    expected = {
        (key, law, arm): set(range(p.draws))
        for key, p in pilot.PILOTS.items()
        for law in p.setups
        for arm in p.arms
    }
    require(
        readings.groupby(["pilot", "setup", "arm"]).draw.agg(set).to_dict() == expected,
        "pilot",
    )
    for key, p in pilot.PILOTS.items():
        for law in p.setups:
            yield Unit(
                "pilot",
                key,
                law,
                p.n,
                p.draws,
                tuple((*pilot.ARMS[a], False) for a in p.arms),
            )
    bp_rows = {
        "pilot": pd.read_csv(
            ROOT / "tests/studies/blip_projection_pilot/m4-pilot-rows.csv.gz",
            usecols=["cell", "replicate"],
        ),
        "property": pd.read_parquet(
            CAN / "blip_projection/property-replicates.parquet",
            columns=["cell", "replicate"],
        ),
    }
    for key in ("snm_s", "snm_p0"):
        scene = bp.SCENES[key]
        for stage, count in [("pilot", 400), ("property", scene.replicates)]:
            records = bp_rows[stage]
            require(
                set(records.loc[records.cell.str.contains(key), "replicate"])
                == set(range(count)),
                stage,
                key,
            )
            yield Unit(
                "projection",
                key,
                scene.law,
                scene.n,
                count,
                ((bp.FITS[key].n_folds, 1, False),),
                stage,
            )


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


@lru_cache(None)
def legacy():
    # Compile just the reviewed pure calculation from the immutable base.
    code = git("show", f"{BASE}:src/cleverly/longitudinal/structural.py")
    body = code[
        code.index("def _cell_information(") : code.index("def _refuse_weak_cells(")
    ]
    namespace = {"np": np}
    exec("from __future__ import annotations\n" + body, namespace)  # noqa: S102 - pinned pure function
    return namespace["_cell_information"]


def information(cells, counts, stats, *, decision=True):
    """Full data, unweighted. Skip well-separated cases by a lower bound."""
    if np.min(counts) >= (11 if decision else 1):
        stats["bounded"] += 1
        return
    from cleverly.longitudinal import structural as s

    # Absent patterns do not participate in the full-data check.
    used = counts.sum(axis=1) > 0
    cells, counts = cells[used], counts[used]
    c, a = np.nonzero(counts)
    times = counts[c, a].astype(int)
    groups = (np.repeat(c, times), np.repeat(a, times), np.ones(times.sum()))
    table = s._CellTable(
        (),
        (),
        cells.astype(float),
        counts.astype(float),
        groups=groups,
        takes=counts > 0,
    )
    old = legacy()(table)
    new = s._cell_information(table)
    require(old[0] == new[0], "changed helper", old, new)
    if not decision:
        stats["helper"] += 1
        return
    value, *_ = s._cell_measure(table, decide=True)
    stats["sparse"] += 1
    stats["exact"] += int(isinstance(value, Fraction))
    require((old[0] >= 5) == (value >= 5), "changed floor", old, value)


def certified(mask, assignment):
    ids = assignment[mask]
    return len(ids) > 0 and np.any(ids != ids[0])


@lru_cache(128)
def candidates(k, r, seed, check):
    from cleverly.longitudinal import structural as s
    from tests.studies import canonical_structural_nested_mean as base

    model = s.StructuralNestedMean(n_folds=k, repeats=r, random_state=seed)
    seeds = model._planned_seeds(r)
    if r > 1:
        seeds = seeds + list(model._replacement_seeds(r, seeds))
        require(len(seeds) == r * s._REDRAW_FACTOR, k, r)
    if check:
        seeds += s._split_seeds(seed, base.CHECK_SPLITS - 1)
    return tuple(seeds)


@lru_cache(256)
def regular(n, k, seed):
    from cleverly.learners import random_partition

    return np.array(random_partition(n, k, seed=seed).assignment)


def folds(u, frame, seed, masks, stats):
    from tests.studies import snmm_few_folds as few

    for k, r, strat in u.plans:
        checks = u.key.startswith("check_")
        seeds = candidates(k, r, seed, checks)
        unresolved = [m for m in masks if m.sum() <= (u.n + k - 1) // k or strat]
        if not unresolved:
            stats["capacity"] += len(seeds)
            continue
        for candidate in seeds:
            if strat:
                labels = few.strata(frame, k)
                assignment = few.make_folds(
                    u.n, k, stratify=labels, random_state=candidate
                ).assignment
            else:
                assignment = regular(u.n, k, candidate)
            stats["partitions"] += 1
            require(
                all(certified(m, assignment) for m in unresolved),
                "loss",
                candidate,
                k,
                strat,
            )


def replay(u, i, stats):
    if u.source in ("few", "floor", "tune"):
        from tests.studies import snmm_cell_floor as floor
        from tests.studies import snmm_few_folds as few

        factory = few if u.source == "few" else floor
        if u.source == "tune":
            rng = np.random.default_rng(floor.tune_seed(u.law, u.n, u.c, i))
            data = floor.LAWS[u.law].draw(u.n, u.c, rng)
        else:
            data, seed = factory.draw_data(u.key, u.law, u.n, u.band, i, u.c)
        a = data["A1"].to_numpy(dtype=int)
        b = data["A2"].to_numpy(dtype=int)
        if u.law == "three_level":
            index = np.zeros_like(a)
            cells = np.ones((1, 1))
        elif u.law == "additive":
            index = 2 * a + data["V"].to_numpy(dtype=int)
            cells = np.array([[1, 0, 0], [1, 0, 1], [1, 1, 0]])
            if u.source != "tune":
                folds(u, data, seed, [index == 0], stats)
        else:
            index = a * data["V"].to_numpy(dtype=int) if "V" in data else a
            cells = np.array([[1, 0], [1, 1]])
        # Relabel observed levels exactly as the numeric treatment parser does.
        _, b = np.unique(b, return_inverse=True)
        k = int(b.max()) + 1
        if k > 1:
            counts = np.bincount(k * index + b, minlength=len(cells) * k).reshape(-1, k)
            information(cells, counts, stats, decision=False)
        else:
            stats["single_level"] += 1
        return

    from tests.studies import blip_projection as bp
    from tests.studies import canonical_structural_nested_mean as base
    from tests.studies import structural_nested_mean_laws as laws
    from tests.studies import structural_nested_mean_properties as prop
    from tests.studies import structural_nested_mean_repeated as rep
    from tests.studies import structural_nested_mean_repeated_properties as rprop
    from tests.studies import structural_nested_mean_repeated_run as pilot
    from tests.studies.evidence.seeds import replicate_seed

    seed = 0
    if u.source == "projection":
        data = bp.draw(u.key, i, u.band)
        seed = bp.fit_seed(u.key, i, u.band)
        features = bp._features(u.law)
        require(features == {1: ["W"], 2: ["L2", "A1"], 3: ["L3"]}, features)
        nodes = ("A1", "A2", "A3")
    else:
        if u.source == "pilot":
            sample = pilot.pilot_seed(u.key, u.law, i)
        elif u.key.startswith("primary/"):
            study = rep if u.source == "repeat" else base
            sample = replicate_seed(study.STUDY, u.key.split("/")[1], i)
        else:
            sample = (rprop if u.source == "repeat" else prop).sample_seed(u.key, i)
        data = laws.sample(u.law, u.n, sample)
        features = laws.setup(u.law).features or {}
        nodes = laws.setup(u.law).law.treatments

    masks = []
    for j, name in enumerate(nodes, 1):
        a = data[name].to_numpy(dtype=int)
        if u.law == "S2W":
            w = data["w"].to_numpy()
            # Kish >= n_group * min(w)/max(w). Scaling cancels.
            require(
                w.min() >= 0.5
                and w.max() <= 2
                and np.bincount(a, minlength=2).min() >= 44,
                "weight",
            )
            stats["weighted"] += 1
            continue
        names = features.get(j, [])
        if not names and u.law != "K":
            continue
        index = np.zeros(len(a), dtype=int)
        for col in names:
            x = data[col].to_numpy()
            require(((x == 0) | (x == 1)).all(), name, col)
            index = index * 2 + x.astype(int)
        patterns = 1 << len(names)
        k = 3 if u.law == "K" else 2
        counts = np.bincount(index * k + a, minlength=patterns * k).reshape(patterns, k)
        cells = np.array(
            [
                [1, *map(int, format(b, f"0{len(names)}b"))] if names else [1]
                for b in range(patterns)
            ]
        )
        information(cells, counts, stats)
        if not names or names == ["A1"]:
            continue
        if len(names) == 1:
            masks.append(index == 0)
        elif names == ["L2", "A1"]:
            masks.extend(index == b for b in range(patterns))
        else:
            require(names == ["W", "A1"] and features[1] == ["W"], features)
    if masks:
        folds(u, data, seed, masks, stats)


def run(task):
    u, start, stop = task
    stats = Counter()
    for i in range(start, stop):
        try:
            replay(u, i, stats)
        except Exception as error:
            raise RuntimeError(u, i) from error
        stats["draws"] += 1
    return stats


def needed(u):
    if u.source in ("few", "floor", "tune"):
        return True
    from tests.studies import structural_nested_mean_laws as laws

    return (
        u.source == "projection"
        or u.law in ("K", "S2W")
        or bool(laws.setup(u.law).features)
    )


def audit(out, workers, commit):
    import pyarrow
    import scipy
    import sklearn
    from cleverly.longitudinal import structural as s

    require(
        git("rev-parse", "HEAD") == git("rev-parse", commit)
        and not git("status", "--porcelain"),
        "checkout",
    )
    require(
        Path(s.__file__).resolve() == ROOT / "src/cleverly/longitudinal/structural.py",
        "import",
    )
    require(
        not git(
            "diff",
            "--name-only",
            BASE,
            "HEAD",
            "--",
            "tests/canonical",
            "tests/studies",
            "tests/discrete_law_blip.py",
            "tests/discrete_law_structural.py",
        ),
        "study input drift",
    )
    require(s.CELL_INFORMATION_FLOOR == 5, "floor")
    units = [*six(), *structural()]
    require(len(set(units)) == len(units), "duplicate")
    tasks = [
        (u, i, min(i + 1000, u.start + u.count))
        for u in units
        if needed(u)
        for i in range(u.start, u.start + u.count, 1000)
    ]
    environment = {
        "platform": platform.platform(),
        "python": sys.version,
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "pyarrow": pyarrow.__version__,
        "scipy": scipy.__version__,
        "sklearn": sklearn.__version__,
    }
    fingerprint = sha256(
        Path(__file__).read_bytes()
        + repr(
            (
                git("rev-parse", "HEAD"),
                units,
                environment,
            )
        ).encode()
    ).hexdigest()
    out.mkdir(exist_ok=True, parents=True)
    path = out / "progress.json"
    state = {"fingerprint": fingerprint, "environment": environment, "completed": {}}
    if path.exists():
        state = json.loads(path.read_text())
    require(state["fingerprint"] == fingerprint, "checkpoint drift")
    done = state["completed"]
    require(set(done) <= set(map(str, range(len(tasks)))), "checkpoint keys")
    pending = [i for i in range(len(tasks)) if str(i) not in done]
    print(
        f"{len(units)} units, {len(pending)} of {len(tasks)} batches left", flush=True
    )
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, result in zip(
            pending, pool.map(run, [tasks[j] for j in pending]), strict=True
        ):
            done[str(i)] = result
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(state, sort_keys=True, indent=1) + "\n")
            tmp.replace(path)
            if len(done) % 10 == 0:
                print(len(done), "/", len(tasks), flush=True)
    summary = {}
    for u in units:
        key = "/".join(
            [u.source, u.key, u.law, u.band, str(u.n), str(u.start), str(u.c)]
        )
        require(key not in summary, key)
        summary[key] = Counter(declared=u.count, algebra=0 if needed(u) else u.count)
    for i, (u, start, stop) in enumerate(tasks):
        result = done[str(i)]
        require(result["draws"] == stop - start, "incomplete batch")
        summary[
            "/".join([u.source, u.key, u.law, u.band, str(u.n), str(u.start), str(u.c)])
        ].update(result)
    total = sum(summary.values(), Counter())
    require(total["declared"] == total["algebra"] + total["draws"], "accounting")
    require(
        git("rev-parse", "HEAD") == git("rev-parse", commit)
        and not git("status", "--porcelain"),
        "drift",
    )
    (out / "summary.json").write_text(
        json.dumps(
            {
                "fingerprint": fingerprint,
                "environment": environment,
                "commit": git("rev-parse", "HEAD"),
                "totals": total,
                "units": summary,
            },
            indent=1,
            sort_keys=True,
        )
        + "\n"
    )
    print(dict(total), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("commit")
    p.add_argument("--workers", type=int, default=3)
    args = p.parse_args()
    audit(args.out, args.workers, args.commit)
