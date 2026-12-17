"""X142 9z Part B: base against head on the stratified incremental MSM study's dose cells.

Fits the MSM unit fixtures plan-9z.md names at n = 20,000 (the strata fixture at 10,000; identity and logit links, strata,
fold-wise targeting, a modifier design, a weight function, in sample and cross-fitted, the
iterative, one-step and bounded solvers), then the continuous-dose configurations of ``tests/studies/stratified_incremental_msm_properties.py``
(``continuous_*``, ``dose_*`` and ``dose_wrong_*``) on their declared keys and seeds, at one BLAS
thread, once with the base worktree and once with the head worktree, each in its own process.
For every fit it records each reported coefficient's estimate, variance and influence-curve
norm, and every numeric field of the rows the study publishes, then compares base and head at
the tolerance plan-9z.md declares before the run: relative 1e-10, absolute 1e-13.

    python rows/X142/9z-measurements/msm_tile_identity.py \
        --base <base worktree>/src --head <head worktree>/src \
        --out rows/X142/9z-measurements/identity.json [--replicates 3]
"""

from __future__ import annotations

import argparse
import json
import os
import pickle
import subprocess
import sys
import tempfile
from pathlib import Path

RTOL, ATOL = 1e-10, 1e-13
#: The unit fixtures' tolerance, plan-9z.md's "frozen copy" comparison: relative 1e-12 with an
#: absolute floor of 1e-14, between base and the head run as one tile (no tiled sum, so the
#: head's arithmetic order is the eager one). The head at its default tile is compared with
#: base at the study tolerance above: a tiled sum reorders the reductions, and an intercept
#: near zero beside a slope of 0.4 reads that rounding at about 7e-12 relative.
FIXTURE_RTOL, FIXTURE_ATOL = 1e-12, 1e-14
#: Column tolerances the implementation review ruled on (plan-9z.md rev 4.2): the
#: identity-link ``quadrature_shift`` record is a difference of two rules' coefficients that
#: agree to rounding, over a standard error, so it is read at an absolute 1e-8 standard errors
#: (the study's own reading starts at 0.05).
COLUMN_ATOL = {"quadrature_shift": 1e-8}
PREFIXES = ("continuous", "dose_")
FIXTURE_N = 20_000
# main's memory guard predicts 13.8 GiB for the three-stratum modifier fixture at 20,000 rows,
# above this 15 GiB machine, so that one fixture runs at 10,000 rows (still past numpy's
# pairwise block).
STRATA_FIXTURE_N = 10_000
# Main raises on these fixtures, from a defect Part B fixes: the weight function's observed
# weights were masked in place on a read-only array. The head's value is then checked only by
# tests/unit/test_msm_node_tiles.py (many tiles against one); any other raise is a miss.
BASE_RAISES = {"fixture/weight function": "ValueError: output array is read-only"}


def _fixtures():  # type: ignore[no-untyped-def]
    """The MSM unit fixtures plan-9z.md names, at n = 20,000 (strata at 10,000): links, strata, fold-wise, a
    modifier design, a weight function, in sample and cross-fitted, and the iterative,
    one-step and bounded solvers."""
    import numpy as np
    import pandas as pd
    from sklearn.linear_model import LinearRegression, LogisticRegression

    from cleverly.estimators import TMLE
    from cleverly.msm import MSM

    class DoseWeight:
        def __call__(self, dose, frame):  # type: ignore[no-untyped-def]
            return 1.0 + 0.1 * np.asarray(dose, dtype=float) ** 2 + 0.05 * np.abs(frame["W1"])

    def frame(strata: int, binary: bool) -> pd.DataFrame:
        rng = np.random.default_rng(3)
        n = FIXTURE_N if strata == 1 else STRATA_FIXTURE_N
        w = rng.normal(size=(n, 3))
        v = rng.integers(0, strata, size=n)
        a = 0.5 * w[:, 0] + rng.normal(size=n)
        mean = 0.4 * a + 0.3 * w.sum(axis=1) + 0.2 * v
        y = (
            rng.binomial(1, 1.0 / (1.0 + np.exp(-mean))).astype(float)
            if binary
            else mean + rng.normal(size=n)
        )
        return pd.DataFrame({"W0": w[:, 0], "W1": w[:, 1], "W2": w[:, 2], "V": v, "A": a, "Y": y})

    cases = {
        "in sample, linear, identity": ({}, {"cross_fit": False, "fluctuation": "linear"}, 1, False),
        "cross-fitted, logistic, modifier": ({"modifiers": ("W1",)}, {}, 1, False),
        "logit link, binary outcome": ({"link": "logit"}, {}, 1, True),
        "strata, modifier": ({"modifiers": ("W2",)}, {}, 3, False),
        "fold-wise": ({}, {"cross_fit": True, "targeting_scheme": "fold"}, 1, False),
        "weight function": ({"weights": DoseWeight(), "weights_kind": "known"}, {}, 1, False),
        "one-step": ({}, {"targeting": "one_step"}, 1, False),
        "bounded step": ({"modifiers": ("W1",)}, {"step_bound": 0.05}, 1, False),
    }
    for label, (declared, options, strata, binary) in cases.items():
        data = frame(strata, binary)
        estimator = TMLE(
            msm=MSM.linear(doses=(-1.0, 1.0), **declared),
            outcome_learner=LogisticRegression(max_iter=1000) if binary else LinearRegression(),
            treatment_learner=LogisticRegression(max_iter=1000),
            q_bounds=None if binary else (-30.0, 30.0),
            random_state=0,
            **options,
        )
        covariates = ["W0", "W1", "W2", *(["V"] if strata > 1 else [])]
        yield label, lambda e=estimator, d=data, c=covariates, s=strata: e.fit(
            d,
            outcome="Y",
            treatment="A",
            treatment_kind="continuous",
            covariates=c,
            **({"strata": ["V"]} if s > 1 else {}),
        )


ONE_TILE = 2**40


def _side(src: str, replicates: int, dump: str, one_tile: bool = False) -> None:
    """Run in a child process: fit the dose keys with the worktree whose ``src`` is given;
    with ``one_tile``, only the fixtures, with the node tiles as large as the data."""
    root = str(Path(src).resolve().parent)
    sys.path[:0] = [src, root]
    os.chdir(root)
    import warnings

    import numpy as np

    from cleverly.estimators import TMLE
    from tests.studies import stratified_incremental_msm_properties as study

    warnings.simplefilter("ignore")
    if one_tile:
        import cleverly.fluctuation.node_arms as node_arms

        node_arms.TILE_BYTES = ONE_TILE
        # Every tiled pass sizes its rows through node_arms.tile_rows (projection_tile_rows
        # included), which reads the module's TILE_BYTES at call time: one tile must then hold
        # every fixture row at far more nodes and a far wider covariate than any fixture has.
        assert node_arms.tile_rows(10_000, 3 * 16) >= FIXTURE_N
        from cleverly.msm import projection_tile_rows

        assert projection_tile_rows(10_000, 16) >= FIXTURE_N
    captured: list[dict[str, list[float]]] = []
    original = TMLE.fit

    def recording(self, *args, **kwargs):  # type: ignore[no-untyped-def]
        out = original(self, *args, **kwargs)
        for result in out.values():
            captured.append(
                {
                    name: [
                        float(e.psi),
                        float(e.variance),
                        float(np.linalg.norm(np.asarray(e.influence_curve, dtype=float))),
                    ]
                    for name, e in result.items()
                }
            )
        return out

    TMLE.fit = recording  # type: ignore[method-assign]
    configurations = tuple(
        key for _, key, _, _ in study.BATCHES if key.startswith(PREFIXES)
    )
    records = {}
    for label, run in _fixtures():
        captured.clear()
        try:
            run()
        except Exception as error:  # noqa: BLE001 - recorded, and judged in _compare
            records[f"fixture/{label}"] = {"error": f"{type(error).__name__}: {error}"}
            print(f"fixture/{label}: raised {error!r}", flush=True)
            continue
        records[f"fixture/{label}"] = {"fits": list(captured), "rows": []}
        print(f"fixture/{label}: {len(captured)} fit(s)", flush=True)
    if one_tile:
        configurations = ()
    for key in study._payloads(replicates, configurations=configurations):
        family, batch, replicate, *_ = key[0]
        captured.clear()
        rows = study._fit_replication(key, study._draw(key))
        numeric = [
            {k: float(v) for k, v in row.items() if isinstance(v, (int, float, np.floating))}
            for row in rows
        ]
        records[f"{family}/{batch}/{replicate}"] = {"fits": list(captured), "rows": numeric}
        print(f"{family}/{batch}/{replicate}: {len(captured)} fit(s), {len(rows)} row(s)", flush=True)
    with open(dump, "wb") as handle:
        pickle.dump(records, handle)


def _compare(base: dict, head: dict, fixture_tolerance: bool = False) -> dict:
    worst = {"relative": 0.0, "absolute": 0.0, "where": None}
    by_label: dict[str, dict[str, float]] = {}
    misses: list[str] = []
    compared = 0
    base_raised: dict[str, str] = {}

    def check(where: str, a: float, b: float) -> None:
        nonlocal compared
        compared += 1
        gap = abs(a - b)
        column = where.rsplit("/", 1)[-1]
        if column in COLUMN_ATOL:
            if gap > COLUMN_ATOL[column]:
                misses.append(f"{where}: base {a!r}, head {b!r}")
        elif fixture_tolerance and where.startswith("fixture/"):
            if gap > FIXTURE_ATOL + FIXTURE_RTOL * abs(a):
                misses.append(f"{where}: base {a!r}, head {b!r}")
        elif gap > ATOL + RTOL * abs(a):
            misses.append(f"{where}: base {a!r}, head {b!r}")
        relative = gap / abs(a) if a else (0.0 if gap == 0 else float("inf"))
        label = where.rsplit("/", 1)[-1]
        entry = by_label.setdefault(label, {"absolute": 0.0, "relative": 0.0, "largest": 0.0})
        entry["absolute"] = max(entry["absolute"], gap)
        entry["largest"] = max(entry["largest"], abs(a))
        if gap > ATOL:
            entry["relative"] = max(entry["relative"], relative)
        if column in COLUMN_ATOL:
            return
        if gap > worst["absolute"]:
            worst["absolute"] = gap
        if relative > worst["relative"] and gap > ATOL:
            worst["relative"], worst["where"] = relative, where

    if not fixture_tolerance and set(base) != set(head):
        misses.append(f"keys differ: {sorted(set(base) ^ set(head))}")
    for key in sorted(set(base) & set(head)):
        b, h = base[key], head[key]
        if "error" in h:
            misses.append(f"{key}: head raised {h['error']}")
            continue
        if "error" in b:
            if BASE_RAISES.get(key) == b["error"]:
                base_raised[key] = b["error"]
            else:
                misses.append(f"{key}: base raised {b['error']}")
            continue
        if len(b["fits"]) != len(h["fits"]) or len(b["rows"]) != len(h["rows"]):
            misses.append(f"{key}: different numbers of fits or rows")
            continue
        for i, (fb, fh) in enumerate(zip(b["fits"], h["fits"])):
            for name in fb:
                for label, x, y in zip(("psi", "variance", "ic_norm"), fb[name], fh.get(name, [])):
                    check(f"{key}/fit{i}/{name}/{label}", x, y)
        for i, (rb, rh) in enumerate(zip(b["rows"], h["rows"])):
            for column in rb:
                if column in rh:
                    check(f"{key}/row{i}/{column}", rb[column], rh[column])
    return {
        "tolerance": {
            "relative": RTOL,
            "absolute": ATOL,
            "fixtures": {"relative": FIXTURE_RTOL, "absolute": FIXTURE_ATOL},
            "columns": COLUMN_ATOL,
        },
        "compared": compared,
        "keys": len(base),
        "largest": worst,
        "by_label": by_label,
        "base_raised": base_raised,
        "misses": misses,
        "passed": not misses,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base")
    parser.add_argument("--head")
    parser.add_argument("--out")
    parser.add_argument("--replicates", type=int, default=3)
    parser.add_argument("--side")
    parser.add_argument("--dump")
    parser.add_argument("--keep", help="a directory to keep each side's records in")
    parser.add_argument("--one-tile", action="store_true")
    parser.add_argument(
        "--reuse", action="store_true", help="keep a side whose records are already in --keep"
    )
    arguments = parser.parse_args()
    if arguments.side:
        _side(arguments.side, arguments.replicates, arguments.dump, arguments.one_tile)
        return
    env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    env.pop("PYTHONPATH", None)
    dumps = {}
    with tempfile.TemporaryDirectory() as temporary:
        scratch = arguments.keep or temporary
        sides = (
            ("base", arguments.base, []),
            ("head", arguments.head, []),
            ("head-one-tile", arguments.head, ["--one-tile"]),
        )
        for label, src, extra in sides:
            dumps[label] = str(Path(scratch) / f"{label}.pkl")
            if arguments.reuse and Path(dumps[label]).exists():
                continue
            subprocess.run(
                [sys.executable, "-I", __file__, "--side", src, "--dump", dumps[label],
                 "--replicates", str(arguments.replicates), *extra],
                check=True,
                env=env,
            )
        loaded = {}
        for label, path in dumps.items():
            with open(path, "rb") as handle:
                loaded[label] = pickle.load(handle)
        report = _compare(loaded["base"], loaded["head"])
        fixtures = {k: v for k, v in loaded["base"].items() if k.startswith("fixture/")}
        report["frozen_copy"] = _compare(fixtures, loaded["head-one-tile"], fixture_tolerance=True)
        report["passed"] = report["passed"] and report["frozen_copy"]["passed"]
    report["base"], report["head"] = arguments.base, arguments.head
    report["replicates"] = arguments.replicates
    Path(arguments.out).write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({k: report[k] for k in ("compared", "keys", "largest", "passed")}, indent=1))
    print(f"{len(report['misses'])} miss(es)")
    frozen = report["frozen_copy"]
    print(f"frozen copy: {frozen['compared']} compared, largest {frozen['largest']}, "
          f"{len(frozen['misses'])} miss(es)")


if __name__ == "__main__":
    main()
