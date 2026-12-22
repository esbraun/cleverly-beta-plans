"""X231 second excluded pilot: 20,000 kept fits in each rare cell, on the shipped correction.

``python near_floor.py CELL --keep 20000 --out DIR`` writes ``DIR/CELL-NNN.csv.gz`` in blocks of 2,000
attempts and stops after the block that reaches ``--keep`` returned fits. A rerun skips the
blocks already written. ``--summary DIR`` prints the coverage, the SE ratio and the joint pass
probability of plan section 5. The seeds are ``[23123, cell, attempt]``, disjoint from pilot 1
(``[231, ...]``, ``[2312, ...]``) and from every named stream of the registered study.
"""
from __future__ import annotations

import argparse
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta, binom

from cleverly.exceptions import CleverlyError
from cleverly.inference.influence import influence_variance
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean

N, FLOOR, BLOCK = 2_000, 6, 2_000
P = 0.0005141505829491666
KEYS = {
    "first": "blip[A1:1:intercept]",
    "second": "blip[A2:1:intercept]",
    "modifier": "blip[A2:1:A1]",
    "contrast": "ate_regimen[a vs n]",
}
TRUTH = {"first": 2.0, "second": 0.5, "modifier": 0.7, "contrast": 3.2}
GATED = {"rare0": ("first", "modifier"), "rare1": ("modifier", "contrast"), "r04b": ("first", "modifier")}
CODE = {"rare0": 1, "rare1": 2, "r04b": 3}


def rows_at_the_rare_level(rng: np.random.Generator, mass: float) -> int:
    """Binomial(N, mass) given at least FLOOR."""
    return max(int(binom.ppf(rng.uniform(binom.cdf(FLOOR - 1, N, mass), 1), N, mass)), FLOOR)


def in_class(cell: str, rng: np.random.Generator) -> tuple[pd.DataFrame, int]:
    rare = 0 if cell == "rare0" else 1
    states = np.array([(w, a, b) for w in (0, 1) for a in (0, 1) for b in (0, 1)])
    w, a, b = states.T
    treated = 0.25 + 0.5 * w
    later = np.where(a == 1, 1 - 2 * P if rare == 0 else 2 * P, 0.5)
    joint = 0.5 * np.where(a == 1, treated, 1 - treated) * np.where(b == 1, later, 1 - later)
    hit = (a == 1) & (b == rare)
    k = rows_at_the_rare_level(rng, joint[hit].sum())
    chosen = np.r_[
        rng.choice(8, k, p=joint * hit / joint[hit].sum()),
        rng.choice(8, N - k, p=joint * ~hit / joint[~hit].sum()),
    ]
    w, a, b = states[rng.permutation(chosen)].T
    l2 = w + a + rng.normal(size=N)
    y = w + l2 + a + (0.5 + 0.7 * a) * b + rng.normal(size=N)
    return pd.DataFrame(dict(W=w, A1=a, L2=l2, A2=b, Y=y)), k


def r04b(rng: np.random.Generator) -> tuple[pd.DataFrame, int]:
    expit = lambda v: 1 / (1 + np.exp(-v))
    k = rows_at_the_rare_level(rng, 0.000514150583)
    hits, rest = [], []
    while sum(map(len, hits)) < k or not rest:
        m = 20_000
        w, u = rng.normal(size=m), rng.normal(size=m)
        a = (rng.uniform(size=m) < expit(w)).astype(float)
        l2 = w + a + u
        b = (rng.uniform(size=m) < expit(0.5 * l2 + 6.4 * a)).astype(float)
        hit, x = (a == 1) & (b == 0), np.c_[w, a, l2, b]
        hits.append(x[hit])
        rest.append(x[~hit][:N])
    x = np.r_[np.vstack(hits)[:k], rest[0][: N - k]][rng.permutation(N)]
    w, a, l2, b = x.T
    y = w + l2 + a + (0.5 + 0.7 * a) * b + rng.normal(size=N)
    return pd.DataFrame(dict(W=w, A1=a.astype(int), L2=l2, A2=b.astype(int), Y=y)), k


def one(task: tuple[str, int]) -> dict[str, object]:
    cell, attempt = task
    rng = np.random.default_rng([23123, CODE[cell], attempt])
    frame, k = r04b(rng) if cell == "r04b" else in_class(cell, rng)
    row: dict[str, object] = {"attempt": attempt, "k": k, "error": ""}
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            result = StructuralNestedMean(
                {"a": 1, "n": 0},
                reference="n",
                blip_features={1: [], 2: ["A1"]},
                outcome_learner=GLM(family="gaussian"),
                treatment_learner=GLM(family="binomial"),
                n_folds=5,
                random_state=attempt,
                simultaneous=False,
            ).fit(
                frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"],
                time_varying=[[], ["L2"]], family="gaussian",
            )
    except CleverlyError as error:
        return row | {"error": str(error)[:60]}
    row["warned"] = int(any("worth of information" in str(w.message) for w in caught))
    pure = dict(zip(("first", "second", "modifier"), result.psi_curve.T)) | {
        "contrast": result.psi_curve.sum(axis=1)
    }
    for key, name in KEYS.items():
        estimate = result[name]
        low, high = estimate.ci
        row |= {
            f"{key}_error": estimate.psi - TRUTH[key],
            f"{key}_se": estimate.std_error,
            f"{key}_first_order_se": influence_variance(pure[key]) ** 0.5,
            f"{key}_covered": int(low <= TRUTH[key] <= high),
        }
    return row


def run(cell: str, keep: int, out: Path, jobs: int) -> None:
    out.mkdir(parents=True, exist_ok=True)
    kept, block = 0, 0
    with ProcessPoolExecutor(jobs) as pool:
        while kept < keep:
            path = out / f"{cell}-{block:03d}.csv.gz"
            if not path.exists():
                tasks = [(cell, i) for i in range(block * BLOCK, (block + 1) * BLOCK)]
                part = path.with_name(path.name + ".part")
                pd.DataFrame(pool.map(one, tasks, chunksize=20)).to_csv(
                    part, index=False, float_format="%.8g", compression="gzip"
                )
                part.rename(path)
            kept += int(pd.read_csv(path)["error"].isna().sum())
            block += 1
            print(cell, "block", block, "kept", kept, flush=True)
    print(cell, "DONE", flush=True)


def passes(p: float, size: int) -> float:
    """The chance that the exact 99% interval at ``size`` fits lies inside [0.94, 0.97]."""
    hits = np.arange(int(0.93 * size), int(0.98 * size))
    low, high = beta.ppf(0.005, hits, size - hits + 1), beta.ppf(0.995, hits + 1, size - hits)
    ok = hits[(low >= 0.94) & (high <= 0.97)]
    return float(binom.cdf(ok[-1], size, p) - binom.cdf(ok[0] - 1, size, p))


def summary(out: Path, keep: int) -> None:
    plugged = []
    for cell, gated in GATED.items():
        frame = pd.concat([pd.read_csv(p) for p in sorted(out.glob(f"{cell}-*.csv.gz"))])
        fits = frame[frame["error"].isna()].head(keep)
        print(f"{cell}: attempts {len(frame)}, kept {len(fits)}, warned {fits['warned'].mean():.4f}")
        print(frame["error"].dropna().value_counts().head(4).to_string())
        for key in KEYS:
            hits, size = int(fits[f"{key}_covered"].sum()), len(fits)
            sd = fits[f"{key}_error"].std()
            ratio, plain = ((fits[f"{key}_{s}"] ** 2).mean() ** 0.5 / sd for s in ("se", "first_order_se"))
            low, high = beta.ppf(0.005, hits, size - hits + 1), beta.ppf(0.995, hits + 1, size - hits)
            gate = "gated" if key in gated else ""
            print(
                f"  {key:9s} coverage {hits / size:.4f} [{low:.4f}, {high:.4f}]  SE ratio {ratio:.4f}"
                f"  first-order {plain:.4f}  {gate}"
            )
            if key in gated:
                plugged.append(hits / size)
    for size in range(60_000, 130_000, 10_000):
        joint = float(np.prod([passes(p, size) for p in plugged]))
        print(f"R = {size:,}: joint coverage pass of the six rare targets {joint:.4f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cell", nargs="?", choices=tuple(GATED))
    parser.add_argument("--keep", type=int, default=20_000)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--summary", action="store_true")
    options = parser.parse_args()
    if options.summary:
        summary(options.out, options.keep)
    elif options.cell is None:
        sys.exit("name a cell, or pass --summary")
    else:
        run(options.cell, options.keep, options.out, options.jobs)
