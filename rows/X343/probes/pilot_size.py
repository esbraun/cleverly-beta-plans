"""Predicted pass probabilities of ``working-model-few-events`` from its pilot (plan 5.1).

Usage: ``python pilot_size.py OUT`` with ``PYTHONPATH=src:.``. Each count of the pilot enters through a
Jeffreys prior, so a pass probability is averaged over the pilot's error.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from cleverly.utils.quantiles import beta_quantile
from tests.studies import projection_thin_cells as thin
from tests.studies import working_model_few_events as study


def passes(hits, fits, size, band):
    """The averaged chance that ``size`` new fits hold the exact 99% interval in ``band``."""
    counts = np.arange(size + 1)
    lower = beta_quantile(0.005, counts, size - counts + 1)
    upper = beta_quantile(0.995, counts + 1, size - counts)
    lower[0], upper[-1] = 0.0, 1.0
    held = counts[(lower >= band[0]) & (upper <= band[1])]
    if not len(held):
        return 0.0
    law = stats.betabinom(size, hits + 0.5, fits - hits + 0.5)
    return float(law.cdf(held[-1]) - law.cdf(held[0] - 1))


def rule_cell(cell, rows):
    out = []
    for target in cell.targets:
        kept = rows[rows["cell"] == study.property_cell(cell.name, target, study.KEPT)]
        today = rows[rows["cell"] == study.property_cell(cell.name, target, study.TODAY)]
        n = len(kept)

        def add(gate, hits, fits, size, band):
            out.append((cell.name, target, gate, int(hits), int(fits), size, passes(hits, fits, size, band)))

        if cell.silent_limit is not None:
            for case, size, band in (
                (study.SILENT, cell.silent_sample, (cell.silent_limit, 1.0)),
                (study.VARIES, cell.varies_sample, (0.0, study.VARIES_LIMIT)),
                (study.EITHER, 0, None),
            ):
                found = study.decisions(kept, case)
                if size:
                    add(case, found.sum(), len(found), size, band)
                    # Whether the run fills the sample: the pilot's count for each replicate, normal.
                    per = kept[f"withheld_{case}"] + (kept["case"] == study.CLASSES.index(case))
                    mean, sd, r = per.mean(), per.std(), cell.replicates
                    chance = stats.norm.sf((size - r * mean) / max(sd * np.sqrt(r + r * r / n), 1e-9))
                    out.append((cell.name, target, f"fill {case}", int(per.sum()), n, size, float(chance)))
            if cell.bystander is not None:
                # The gate reads one fit for each replicate. The pilot counted every attempt, so its count
                # is at least that of those fits.
                add("bystander", kept["bystander"].sum(), n, cell.replicates, (0.0, study.VARIES_LIMIT))
        if cell.coverage:
            add("coverage", kept["covered"].sum(), n, study.SAMPLE, (study.COVERAGE_FLOOR, 1.0))
            add("control", today["covered"].sum(), n, study.SAMPLE, (0.0, study.NOMINAL - 1e-12))
        if cell.loss_limit is not None:
            add("loss", today["withheld"].sum(), n, study.LOSS_SAMPLE, (0.0, cell.loss_limit))
    return out


def se_ratio(psi, se, size):
    """The averaged chance that the 99% bootstrap interval of the SE ratio stays in its band."""
    rng = np.random.default_rng(1)
    n = len(psi)
    draws = []
    for _ in range(1_000):
        at = rng.integers(0, n, n)
        draws.append(np.sqrt(np.mean(se[at] ** 2)) / psi[at].std())
    value = np.sqrt(np.mean(se**2)) / psi.std()
    pilot = float(np.std(draws))
    run = pilot * np.sqrt(n / size)
    spread, z = np.hypot(pilot, run), stats.norm.ppf(0.995)
    low, high = thin.SE_RATIO_BAND
    ends = stats.norm.cdf(low + z * run, value, spread) + stats.norm.sf(high - z * run, value, spread)
    return float(value), pilot, float(1.0 - ends)


def thin_cell(cell, rows, size):
    """The gates of ``projection-thin-cells`` on one of the two larger hazard cells at ``size`` fits."""
    out = []
    groups = dict(tuple(rows.groupby("cell")))
    for target in (*cell.gated, *cell.widths):
        name = study.property_cell(cell.name, target, thin.SHIPPED)
        plain = groups[study.property_cell(cell.name, target, thin.FIRST_ORDER)]
        own = groups[name]
        n = len(own)
        if target in cell.widths:
            ratio = own["width"].to_numpy() - thin.WIDTH_LIMIT * plain["width"].to_numpy()
            read = min(size, study.SAMPLE)
            p = stats.norm.cdf(0.0, ratio.mean(), ratio.std() * np.sqrt(1 / n + 1 / read))
            value = own["width"].mean() / plain["width"].mean()
            out.append((cell.name, target, "width", value, n, read, float(p)))
            continue
        hits = int(own["covered"].sum())
        out.append((cell.name, target, "coverage", hits, n, size, passes(hits, n, size, cell.band(target))))
        value, _, p = se_ratio(own["estimate"].to_numpy(), own["std_error"].to_numpy(), size)
        out.append((cell.name, target, "se_ratio", value, n, size, p))
        hits = int(plain["covered"].sum())
        # The control fails its band from below, so its upper limit is under the nominal level too.
        p = passes(hits, n, size, (0.0, min(cell.band(target)[0], thin.NOMINAL)))
        if cell.control:
            out.append((cell.name, target, "control (whole interval below the band)", hits, n, size, p))
    # A share of the attempts, held to its limit as a number: the attempts lost before each kept fit.
    first = groups[study.property_cell(cell.name, cell.gated[0], thin.SHIPPED)]
    lost, tried = first["lost_withheld"] + first["lost_unclassified"], first["fit_attempts"]
    gap = (lost - thin.WITHHELD_LIMIT * tried).to_numpy(float)
    p = stats.norm.cdf(0.0, gap.mean(), gap.std() * np.sqrt(1 / n + 1 / size))
    out.append((cell.name, "all", "withheld", lost.sum() / tried.sum(), n, size, float(p)))
    return out


def main(root):
    out, missing = [], []
    for name, cell in study.CELLS.items():
        files = sorted(Path(root).glob(f"{name}-*.pkl"))
        if not files:
            missing.append(name)
            continue
        out += rule_cell(cell, pd.concat(map(pd.read_pickle, files), ignore_index=True))
    table = pd.DataFrame(out, columns=["cell", "target", "gate", "hits", "fits", "size", "p"])
    pd.set_option("display.width", 200, "display.max_rows", 500)
    print(table.round(4).to_string())
    print("missing", missing)
    print(table.groupby("cell")["p"].apply(lambda p: 1 - (1 - p).sum()).round(4).to_string())
    print("sum of misses", round(float((1 - table["p"]).sum()), 4))
    for name, cell in study.THIN_CELLS.items():
        files = sorted(Path(root).glob(f"{name}-*.pkl"))
        if files:
            rows = pd.concat(map(pd.read_pickle, files), ignore_index=True)
            for size in (60_000, 100_000, 160_000):
                table = pd.DataFrame(thin_cell(cell, rows, size), columns=table.columns)
                miss = float((1 - table["p"]).sum())
                print(table.round(4).to_string(), f"\n{name} at {size}: sum of misses {miss:.4f}")


if __name__ == "__main__":
    main(sys.argv[1])
