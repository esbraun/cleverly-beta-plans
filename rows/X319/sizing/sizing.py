"""The sizing pilot of ``projection-thin-cells`` (X319): 20,000 kept fits a gated cell, its own seed.

Run it from a cleverly-tmle checkout at the commit of the brief::

    OMP_NUM_THREADS=1 PYTHONPATH=. .venv/bin/python <this file> run OUT --shard 0/2 --jobs 4
    PYTHONPATH=. .venv/bin/python <this file> read OUT [--kept 20000]

``run`` writes one parquet of the study's own property rows for each block of 500 kept fits, and skips
a block whose file is there. So a stopped run resumes when it is started again. The draws use the root
``PILOT_SEED`` of the study, so no declared sample is read. ``read`` gives each gate's reading and its
predictive probability to pass at the declared size, with the pilot's own error in it.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import beta, betabinom, norm

from tests.studies import projection_thin_cells as study
from tests.studies import projection_thin_cells_properties as properties
from tests.studies.evidence.inference import clopper_pearson

BLOCK, KEPT, LEVEL = 500, 20_000, 0.99
SIDE = ["cell", "role", "replicate", "estimate", "std_error", "truth", "covered", "rejected",
        "width", "pvalue", "reference_df", "units", "deciding_rows", "followers",
        *[c for c in properties.SIDE_COLUMNS if c.startswith(("fit_", "lost_"))]]  # fmt: skip


def block(name: str, start: int, stop: int, path: Path) -> None:
    rows = []
    for index in range(start, stop):
        rows += properties._fit((name, index, stop, study.PILOT_SEED), None)
    part = path.with_suffix(".part")
    pd.DataFrame(rows)[SIDE].to_parquet(part, index=False)
    part.rename(path)


def run(out: Path, shard: str, jobs: int, kept: int) -> None:
    out.mkdir(parents=True, exist_ok=True)
    own, count = (int(v) for v in shard.split("/"))
    tasks = [
        (name, start, min(start + BLOCK, kept), out / f"{name}.{start:06d}.parquet")
        for name, cell in study.CELLS.items()
        if cell.kind != "reported"
        for start in range(0, kept, BLOCK)
    ]
    # Blocks of every cell go to every shard, so the shards take the same time.
    tasks = [t for i, t in enumerate(tasks) if i % count == own and not t[3].exists()]
    print(f"{len(tasks)} blocks to run", flush=True)
    done = Parallel(n_jobs=jobs, return_as="generator_unordered")(delayed(block)(*t) for t in tasks)
    for i, _ in enumerate(done, 1):
        if i % 20 == 0:
            print(f"{i} of {len(tasks)}", flush=True)


def _acceptable(size: int, passes) -> tuple[int, int]:
    """The least and the greatest count whose exact interval passes; the set is an interval."""
    counts = np.arange(size + 1)
    a = 1.0 - LEVEL
    low = np.where(counts == 0, 0.0, beta.ppf(a / 2, counts, size - counts + 1))
    high = np.where(counts == size, 1.0, beta.ppf(1 - a / 2, counts + 1, size - counts))
    good = np.flatnonzero(passes(low, high))
    assert np.all(np.diff(good) == 1)
    return int(good[0]), int(good[-1])


def predictive(hits: int, fits: int, size: int, passes) -> float:
    """The chance that ``size`` new fits pass, under a flat prior on the rate and the pilot."""
    first, last = _acceptable(size, passes)
    law = betabinom(size, hits + 1, fits - hits + 1)
    return float(law.cdf(last) - (law.cdf(first - 1) if first else 0.0))


def _ratio_pass(psi: np.ndarray, se: np.ndarray, size: int) -> tuple[float, float]:
    """The SE ratio and its predictive chance to pass: the log ratio's delta-method normal."""
    ratio = float(np.sqrt(np.mean(se**2)) / np.std(psi, ddof=1))
    centred = (psi - psi.mean()) ** 2
    curve = 0.5 * (se**2 / np.mean(se**2) - centred / centred.mean())
    unit = float(np.std(curve))
    spread = unit * math.sqrt(1 / psi.size + 1 / size)
    half = norm.ppf(0.5 + LEVEL / 2) * unit / math.sqrt(size)
    low, high = (math.log(v) for v in study.SE_RATIO_BAND)
    at = math.log(ratio)
    return ratio, float(norm.cdf((high - half - at) / spread) - norm.cdf((low + half - at) / spread))


def read(out: Path, kept: int) -> None:
    rows = pd.concat([pd.read_parquet(p) for p in sorted(out.glob("*.parquet"))])
    rows = rows[rows["replicate"] < kept]
    groups = dict(tuple(rows.groupby("cell")))
    table = []
    for name, cell in study.CELLS.items():
        for target in cell.targets if cell.kind != "reported" else ():
            if target not in cell.gated and target != study.JOINT:
                continue
            ship = groups[study.property_cell(name, target)]
            first = groups[study.property_cell(name, target, study.FIRST_ORDER)]
            size = cell.replicates(target)
            joint = target == study.JOINT
            band = study.JOINT_BAND if joint else study.coverage_band(cell)
            column = "rejected" if joint else "covered"
            hits = int(ship[column].sum())
            inside = lambda lo, hi, b=band: (lo >= b[0]) & (hi <= b[1])  # noqa: E731
            interval = clopper_pearson(hits, len(ship), confidence_level=LEVEL)
            record = {
                "cell": name, "target": target, "pilot": len(ship), "size": size,
                "rate": hits / len(ship), "low": interval.low, "high": interval.high,
                "predictive": predictive(hits, len(ship), size, inside),
                "units": ship["units"].median(),
                "t_share": ship["reference_df"].notna().mean(),
                "lost": 1 - len(ship) / ship["fit_attempts"].sum(),
                "unnamed": (ship["lost_withheld"] + ship["lost_unclassified"]).sum()
                / ship["fit_attempts"].sum(),
                "bias_z": math.nan if joint else (ship["estimate"] - ship["truth"]).mean()
                / ship["estimate"].std() * math.sqrt(len(ship)),
            }  # fmt: skip
            before = int(first[column].sum())
            record["first_order"] = before / len(first)
            if joint:
                record["rate_01"] = (ship["pvalue"] < 0.01).mean()
                if cell.joint_control:
                    fails = lambda lo, hi, b=band: (lo > study.ALPHA) & ~inside(lo, hi)  # noqa: E731
                    record["control"] = predictive(before, len(first), size, fails)
            else:
                record["se_ratio"], record["se_predictive"] = _ratio_pass(
                    ship["estimate"].to_numpy(), ship["std_error"].to_numpy(), size
                )
                if cell.control:
                    fails = lambda lo, hi, b=band: (hi < study.NOMINAL) & ~inside(lo, hi)  # noqa: E731
                    record["control"] = predictive(before, len(first), size, fails)
            table.append(record)
        for target in cell.widths if cell.kind != "reported" else ():
            ship = groups[study.property_cell(name, target)]
            first = groups[study.property_cell(name, target, study.FIRST_ORDER)]
            ratio = ship["width"].mean() / first["width"].mean()
            print(f"width {name} {target} {ratio:.5f}", "" if ratio < study.WIDTH_LIMIT else "FAILS")
    frame = pd.DataFrame(table)
    pd.set_option("display.width", 250, "display.max_rows", 200, "display.max_columns", 30)
    print(frame.round(4).to_string(index=False))
    frame.to_csv(out / "reading.csv", index=False)
    misses = sum((1 - frame[c].dropna()).sum() for c in ("predictive", "se_predictive", "control"))
    print(f"sum of the predictive misses {misses:.3f}, at most 0.10 asked")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("run", "read"))
    parser.add_argument("out", type=Path)
    parser.add_argument("--shard", default="0/1")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--kept", type=int, default=KEPT)
    a = parser.parse_args()
    run(a.out, a.shard, a.jobs, a.kept) if a.mode == "run" else read(a.out, a.kept)
