r"""X22 baseline pins: bit-exact fingerprints of the default paths of every fitting engine.

Plan: ``X22-plan.md`` I-3.1, layer 1 (rev 3.2).  This file lives in the plans repo and is never
committed to ``cleverly-tmle``.  It writes ``pins.json`` and ``meta.json`` into an output
directory.  ``pins.json`` holds ``float.hex`` of the estimates, influence curves, fluctuation
epsilons, traces, scores and cross-validated risks that a default fit produces.  A long array
(more than ``INLINE`` entries) is stored as its length, its first three entries in hex and the
sha256 of its float64 bytes, which is exact.

Run it at the base from a worktree, so the base source is the one that is imported::

    cd <wt>
    PYTHONPATH=<wt>/src:<wt> OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
        <python> /home/claude/cleverly-beta-plans/_x22_baseline_pins.py write --out <dir>

Then compare two directories::

    <python> /home/claude/cleverly-beta-plans/_x22_baseline_pins.py compare <dirA> <dirB>

``compare`` exits 1 on any differing entry and 2 when both directories name the same source tree,
commit and diff hash, unless ``--same-source`` declares an A/A run.

Matrix.  Part A re-runs the first replicate of every registered study that has a Python runner
(the same registry the replay tool reads, minus nothing) with every ``fit`` captured, so each
registered configuration is pinned beyond its estimate and standard error.  Part B fits the
engines and options that no registered study reaches (one-step TMLE, the two DRTMLE update
orders, every C-TMLE strategy, a clustered and a weighted fit, X38 long panels, SDR and
longitudinal IPSI with explicit learners).  ``--list`` prints every entry name, ``--only`` filters
by substring.  Run time on 4 vCPU: see ``X22-progress.md``.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import importlib
import json
import os
import platform
import subprocess
import sys
import time
import warnings
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import numpy as np

INLINE = 64
#: Captured fits kept per registered study (a bootstrap study refits many times).
MAX_CAPTURES = 8
#: Attribute names the walker never enters: provenance, fitted objects and the data itself.
SKIP = frozenset(
    {
        "data",
        "provenance",
        "run_id",
        "estimator",
        "config",
        "method",
        "fitted_method",
        "identified_effect",
        "assessment_cache",
        "replay_recipe",
        "learner",
        "learners",
        "model",
        "models",
        "elapsed",
        "seconds",
        "time_seconds",
        "timing",
        "timings",
        "mechanism_fits",
        "replayability",
        "parameter_keys",
        "split_plan",
        "origin",
        "sensitivity",
        "nuisance",
        "nuisances",
    }
)
MAX_DEPTH = 9


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hexfloat(value: float) -> str:
    return float(value).hex()


def encode_array(array: np.ndarray) -> Any:
    flat = np.ascontiguousarray(array, dtype=np.float64).ravel()
    if flat.size <= INLINE:
        return {"shape": list(array.shape), "hex": [hexfloat(v) for v in flat]}
    return {
        "shape": list(array.shape),
        "head": [hexfloat(v) for v in flat[:3]],
        "sum": hexfloat(float(np.sum(flat))),
        "sha256": sha_bytes(flat.tobytes()),
    }


def walk(obj: Any, path: str, out: dict[str, Any], seen: set[int], depth: int = 0) -> None:
    """Record every numeric leaf reachable from ``obj`` through dataclasses and containers."""
    if depth > MAX_DEPTH or obj is None:
        return
    if isinstance(obj, bool | np.bool_):
        out[path] = bool(obj)
        return
    if isinstance(obj, int | np.integer):
        out[path] = int(obj)
        return
    if isinstance(obj, float | np.floating):
        out[path] = hexfloat(float(obj))
        return
    if isinstance(obj, str):
        out[path] = obj if len(obj) <= 200 else "sha256:" + sha_bytes(obj.encode())
        return
    if isinstance(obj, np.ndarray):
        if obj.dtype.kind in "fiub":
            out[path] = encode_array(obj.astype(np.float64))
        return
    if callable(obj) and not dataclasses.is_dataclass(obj):
        return
    ident = id(obj)
    if ident in seen:
        return
    seen = seen | {ident}
    if isinstance(obj, dict):
        for key in sorted(obj, key=str):
            walk(obj[key], f"{path}[{key!s}]", out, seen, depth + 1)
        return
    if isinstance(obj, list | tuple):
        for i, item in enumerate(obj):
            walk(item, f"{path}[{i}]", out, seen, depth + 1)
        return
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        for field in dataclasses.fields(obj):
            if field.name in SKIP:
                continue
            walk(getattr(obj, field.name, None), f"{path}.{field.name}", out, seen, depth + 1)
        return


def fingerprint_result(result: Any) -> dict[str, Any]:
    """The pinned content of one fitted result, whichever engine produced it."""
    sub = getattr(result, "results", None)
    if isinstance(sub, dict) and not hasattr(result, "estimates"):
        # ``TMLE.fit`` returns a TMLEResultSet: one TMLEResult per level of the intermediate.
        merged: dict[str, Any] = {}
        for level in sorted(sub, key=str):
            for key, value in fingerprint_result(sub[level]).items():
                merged[f"results[{level}].{key}"] = value
        return merged
    out: dict[str, Any] = {}
    roots = (
        "estimates",  # point and longitudinal: psi, influence_curve, variance, n_clusters
        "fluctuations",  # point: Fluctuation per group (epsilon, trace, score, targeted)
        "cv_targeting",  # CV-TMLE detail
        "ctmle_selection",  # C-TMLE: train and cv risks, selected
        "solved_corrections",
        "covariance",
        "fits",  # longitudinal: RegimenFit.steps with the per-node Fluctuation
        "msm_fits",
        "fold_mechanisms",
        "simultaneous",
        "repeats",
    )
    for name in roots:
        try:
            value = getattr(result, name)
        except Exception:  # an optional attribute that raises on this result kind
            continue
        walk(value, name, out, set())
    for name in ("n", "n_repeats", "inference_status"):
        try:
            walk(getattr(result, name), name, out, set())
        except Exception:
            continue
    return out


class Capture:
    """Record each fitted result of ``TMLE.fit``, ``_SequentialEstimator.fit`` and ``IPSI.fit``."""

    def __init__(self, limit: int = MAX_CAPTURES) -> None:
        self.limit = limit
        self.results: list[tuple[str, Any]] = []
        self._patched: list[tuple[type, str, Any]] = []
        self._ids: set[int] = set()

    def __enter__(self) -> Capture:
        from cleverly.estimators import TMLE
        from cleverly.longitudinal import estimator as seq

        for cls in (TMLE, seq._SequentialEstimator, seq.IPSI):
            original = cls.__dict__.get("fit")
            if original is None:
                continue
            self._patched.append((cls, "fit", original))
            setattr(cls, "fit", self._wrap(original))
        return self

    def _wrap(self, original: Callable[..., Any]) -> Callable[..., Any]:
        capture = self

        def fit(estimator: Any, *args: Any, **kwargs: Any) -> Any:
            result = original(estimator, *args, **kwargs)
            if id(result) not in capture._ids and len(capture.results) < capture.limit:
                capture._ids.add(id(result))
                capture.results.append((type(estimator).__name__, result))
            return result

        fit.__wrapped__ = original  # type: ignore[attr-defined]
        return fit

    def __exit__(self, *exc: object) -> None:
        for cls, name, original in reversed(self._patched):
            setattr(cls, name, original)


# --------------------------------------------------------------------------------------------
# Part A: every registered study, first replicate.
# --------------------------------------------------------------------------------------------


def registered_studies() -> list[Any]:
    from tests.studies.evidence.registry import registered

    return [r for r in registered() if hasattr(importlib.import_module(r.runner_module), "draw_and_fit")]


def study_entry(record: Any) -> dict[str, Any]:
    module = importlib.import_module(record.runner_module)
    entry: dict[str, Any] = {}
    with Capture() as capture, warnings.catch_warnings():
        warnings.simplefilter("ignore")
        phase = module.draw_and_fit(replicates=1, n=record.n, n_jobs=1)
    rows = phase.rows.sort_values(["scenario", "replicate", "estimand"]) if len(phase.rows) else phase.rows
    entry["rows"] = {
        f"{r.scenario}|{r.estimand}": {
            "estimate": hexfloat(r.estimate),
            "std_error": hexfloat(r.std_error),
        }
        for r in rows.itertuples()
    }
    entry["captured"] = [kind for kind, _ in capture.results]
    for i, (kind, result) in enumerate(capture.results):
        entry[f"fit{i}:{kind}"] = fingerprint_result(result)
    return entry


# --------------------------------------------------------------------------------------------
# Part B: configurations that no registered study reaches, fitted directly with GLM learners.
# --------------------------------------------------------------------------------------------


def _point_frame(n: int = 400, seed: int = 11, *, cluster: bool = False, weights: bool = False) -> Any:
    import pandas as pd

    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 3))
    g = 1 / (1 + np.exp(-(0.5 * w[:, 0] - 0.4 * w[:, 1])))
    a = rng.binomial(1, g)
    py = 1 / (1 + np.exp(-(-0.3 + 0.6 * w[:, 0] + 0.5 * a - 0.2 * w[:, 2])))
    y = rng.binomial(1, py)
    yc = 0.5 + 0.4 * w[:, 0] + 0.6 * a + rng.normal(scale=0.5, size=n)
    frame = pd.DataFrame(
        {"Y": y, "YC": yc, "A": a, "W1": w[:, 0], "W2": w[:, 1], "W3": w[:, 2]}
    )
    if cluster:
        frame["C"] = np.repeat(np.arange(n // 8), 8)[:n]
    if weights:
        frame["WT"] = 0.5 + rng.uniform(size=n)
    return frame


def _learners() -> tuple[Any, Any]:
    from sklearn.linear_model import LinearRegression, LogisticRegression

    return LinearRegression(), LogisticRegression(max_iter=1000)


def _fit_tmle(**kwargs: Any) -> Any:
    from cleverly.estimators import TMLE

    outcome, treatment = _learners()
    estimator = TMLE(
        outcome_learner=kwargs.pop("outcome_learner", outcome),
        treatment_learner=treatment,
        random_state=0,
        cross_fit=False,
        **{k: v for k, v in kwargs.items() if k not in {"frame", "fit"}},
    )
    return estimator.fit(kwargs["frame"], **kwargs.get("fit", {}))


def _logit_outcome() -> Any:
    from sklearn.linear_model import LogisticRegression

    return LogisticRegression(max_iter=1000)


def part_b_entries() -> dict[str, Callable[[], list[Any]]]:
    """Name -> callable returning the fitted results to pin."""
    from cleverly import (
        ATE,
        CausalStudy,
        CollaborativeTMLEMethod,
        CrossFitting,
        DRTMLEMethod,
        ModelSpec,
        PointTreatment,
        Runtime,
        Targeting,
        TMLEMethod,
    )

    def study(frame: Any, **design: Any) -> Any:
        return CausalStudy(
            frame,
            design=PointTreatment(
                outcome=design.pop("outcome", "Y"),
                treatment="A",
                adjustment=("W1", "W2", "W3"),
                **design,
            ),
        )

    def estimate(effect: Any, method: Any) -> list[Any]:
        return [effect.estimate(method=method)]

    outcome, treatment = _learners()
    logit = _logit_outcome()

    def models(binary: bool = True) -> Any:
        return ModelSpec(
            outcome_learner=_logit_outcome() if binary else outcome, treatment_learner=treatment
        )

    runtime = Runtime(random_state=0, n_jobs=1)
    no_cf = CrossFitting(enabled=False)
    out: dict[str, Callable[[], list[Any]]] = {}

    out["tmle-one-step"] = lambda: estimate(
        study(_point_frame()).identify(ATE()),
        TMLEMethod(
            models=models(),
            cross_fitting=no_cf,
            targeting=Targeting(algorithm="one_step"),
            runtime=runtime,
        ),
    )
    out["tmle-linear-fluctuation"] = lambda: estimate(
        study(_point_frame()).identify(ATE()),
        TMLEMethod(
            models=models(False),
            cross_fitting=no_cf,
            targeting=Targeting(fluctuation="linear"),
            runtime=runtime,
        ),
    )
    out["tmle-continuous-outcome"] = lambda: estimate(
        study(_point_frame(), outcome="YC").identify(ATE()),
        TMLEMethod(models=models(False), cross_fitting=no_cf, runtime=runtime),
    )
    out["tmle-clustered-weighted"] = lambda: estimate(
        study(_point_frame(cluster=True, weights=True), cluster="C", weights="WT").identify(ATE()),
        TMLEMethod(models=models(), cross_fitting=no_cf, runtime=runtime),
    )
    out["tmle-crossfit-3"] = lambda: estimate(
        study(_point_frame()).identify(ATE()),
        TMLEMethod(
            models=models(),
            cross_fitting=CrossFitting(enabled=True, n_folds=3, learner_folds=3),
            runtime=runtime,
        ),
    )
    for order in ("drtmle", "benkeser"):
        out[f"drtmle-order-{order}"] = (
            lambda order=order: estimate(
                study(_point_frame()).identify(ATE()),
                DRTMLEMethod(
                    models=models(),
                    cross_fitting=no_cf,
                    update_order=order,
                    reduced_outcome_learner=outcome,
                    reduced_treatment_learner=treatment,
                    runtime=runtime,
                ),
            )
        )
    for strategy in ("greedy", "ordered", "discrete"):
        out[f"ctmle-{strategy}"] = (
            lambda strategy=strategy: estimate(
                study(_point_frame()).identify(ATE()),
                CollaborativeTMLEMethod(
                    models=models(),
                    cross_fitting=no_cf,
                    strategy=strategy,
                    **(
                        {"ordering": ("W1", "W2", "W3")}
                        if strategy == "ordered"
                        else {"candidates": ((), ("W1",), ("W1", "W2"), ("W1", "W2", "W3"))}
                        if strategy == "discrete"
                        else {}
                    ),
                    runtime=runtime,
                ),
            )
        )
    del logit
    return out


def part_b_longitudinal() -> dict[str, Callable[[], list[Any]]]:
    """LTMLE, SDR and IPSI with learned GLM nuisances, and X38 long panels."""
    from sklearn.linear_model import LinearRegression, LogisticRegression

    from cleverly.datasets import make_longitudinal
    from cleverly.interventions import Incremental
    from cleverly.longitudinal import IPSI, LTMLE, SDR, DynamicRegimen, Regimen, each_node
    from tests.unit import test_long_panel as lp

    nodes = {
        "treatment": ["A1", "A2"],
        "baseline": ["W1", "W2"],
        "time_varying": [[], ["L2"]],
        "censoring": ["C1", "C2"],
    }

    def learners(**extra: Any) -> dict[str, Any]:
        return {
            "outcome_learner": LinearRegression(),
            "pseudo_learner": LinearRegression(),
            "treatment_learner": LogisticRegression(max_iter=1000),
            "censoring_learner": LogisticRegression(max_iter=1000),
            "n_folds": 1,
            "random_state": 0,
            "simultaneous": False,
            **extra,
        }

    def wide() -> Any:
        return make_longitudinal(n=400, seed=5)[0]

    def regimens() -> list[Any]:
        return {  # type: ignore[return-value]
            "never": 0,
            "always": 1,
            "rule": DynamicRegimen(
                "rule", (1, lambda h: (np.asarray(h["L2"]) > 0).astype(float)), rule_kind="known"
            ),
        }

    out: dict[str, Callable[[], list[Any]]] = {}
    out["ltmle-learned-glm"] = lambda: [
        LTMLE(regimens(), reference="never", **learners()).fit(wide(), outcome="Y", **nodes)
    ]
    out["ltmle-crossfit-2"] = lambda: [
        LTMLE(regimens(), reference="never", **learners(n_folds=2)).fit(
            wide(), outcome="Y", **nodes
        )
    ]
    out["sdr-learned-glm"] = lambda: [
        SDR(regimens(), reference="never", **learners()).fit(wide(), outcome="Y", **nodes)
    ]
    out["ipsi-learned-glm"] = lambda: [
        IPSI([Incremental(1.0), Incremental(2.0)], **learners()).fit(wide(), outcome="Y", **nodes)
    ]
    long_regimens = lambda: [  # noqa: E731
        Regimen("none", ("none",) * 3),
        Regimen("always", ("offer",) * 3),
        DynamicRegimen("engaged", each_node(lp.engaged, 3), rule_kind="known"),
    ]
    lp_learners = lambda **extra: {**lp.learners(), **extra}  # noqa: E731
    out["ltmle-long-panel"] = lambda: [
        LTMLE(long_regimens(), reference="none", **lp_learners()).fit(
            lp.build(lp.long_panel(n=400, seed=2))
        )
    ]
    out["sdr-long-panel"] = lambda: [
        SDR(long_regimens(), reference="none", **lp_learners()).fit(
            lp.build(lp.long_panel(n=400, seed=2))
        )
    ]
    return out


# --------------------------------------------------------------------------------------------
# Driver
# --------------------------------------------------------------------------------------------


def source_meta() -> dict[str, Any]:
    import cleverly

    file = Path(cleverly.__file__).resolve()
    root = file.parents[2]

    def git(*args: str) -> bytes:
        return subprocess.run(
            ["git", *args], cwd=root, capture_output=True, check=False
        ).stdout

    untracked = git("ls-files", "--others", "--exclude-standard", "--", "src").decode().splitlines()
    hasher = hashlib.sha256()
    for name in sorted(untracked):
        hasher.update(name.encode() + b"\0" + (root / name).read_bytes() + b"\0")
    return {
        "cleverly_file": str(file),
        "tree": str(root),
        "head": git("rev-parse", "HEAD").decode().strip(),
        "diff_sha256": sha_bytes(git("diff", "HEAD")),
        "untracked_src_sha256": hasher.hexdigest(),
        "threads": {
            k: os.environ.get(k)
            for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
        },
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "numpy": np.__version__,
    }


def entries(names: list[str] | None) -> Iterator[tuple[str, Callable[[], dict[str, Any]]]]:
    for record in registered_studies():
        key = f"study:{record.slug}"
        if names and not any(n in key for n in names):
            continue
        yield key, lambda record=record: study_entry(record)
    for table in (part_b_entries(), part_b_longitudinal()):
        for name, make in table.items():
            key = f"direct:{name}"
            if names and not any(n in key for n in names):
                continue

            def run(make: Callable[[], list[Any]] = make) -> dict[str, Any]:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    results = make()
                return {f"fit{i}": fingerprint_result(r) for i, r in enumerate(results)}

            yield key, run


def write(out_dir: Path, names: list[str] | None) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = source_meta()
    pins: dict[str, Any] = {}
    timings: dict[str, float] = {}
    failures: dict[str, str] = {}
    started = time.time()
    for key, run in entries(names):
        tick = time.time()
        try:
            pins[key] = run()
        except Exception as error:
            failures[key] = f"{type(error).__name__}: {error}"[:300]
        timings[key] = round(time.time() - tick, 2)
        print(f"{key}: {timings[key]} s" + (f" FAILED {failures[key]}" if key in failures else ""), flush=True)
    meta["seconds"] = round(time.time() - started, 1)
    meta["timings"] = timings
    meta["failures"] = failures
    text = json.dumps(pins, sort_keys=True, indent=1)
    (out_dir / "pins.json").write_text(text + "\n")
    meta["pins_sha256"] = sha_bytes((text + "\n").encode())
    (out_dir / "meta.json").write_text(json.dumps(meta, sort_keys=True, indent=1) + "\n")
    print(f"pins.json sha256 {meta['pins_sha256']}  total {meta['seconds']} s  failures {len(failures)}")
    return 1 if failures else 0


# A field that a group adds to a dataclass the pins walk appears in B only. It is accepted when
# its last dotted name is listed here and its value is the default the group declares, because
# the gate proves that nothing the old code computed has moved. G3a adds Fluctuation.stopping
# (thresholds is None under the default and is not a numeric leaf). G7 adds Fluctuation.best_iterate
# (and FoldFluctuation.best_iterate), None under iterate="last". Later groups append theirs.
NEW_LEAF_DEFAULTS: dict[str, Any] = {"stopping": "relative", "best_iterate": None}


def _is_default_new_leaf(key: str, value: Any) -> bool:
    name = key.rsplit(".", 1)[-1]
    return name in NEW_LEAF_DEFAULTS and value == NEW_LEAF_DEFAULTS[name]


def diff_leaves(a: Any, b: Any, path: str = "") -> Iterator[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        for key in sorted(set(a) | set(b)):
            if key not in a and _is_default_new_leaf(key, b[key]):
                continue
            if key not in a or key not in b:
                yield f"{path}/{key}: only in {'A' if key in a else 'B'}"
            else:
                yield from diff_leaves(a[key], b[key], f"{path}/{key}")
    elif a != b:
        yield f"{path}: {str(a)[:60]} != {str(b)[:60]}"


def compare(dir_a: Path, dir_b: Path, same_source: bool) -> int:
    meta_a = json.loads((dir_a / "meta.json").read_text())
    meta_b = json.loads((dir_b / "meta.json").read_text())
    keys = ("tree", "head", "diff_sha256", "untracked_src_sha256")
    if all(meta_a[k] == meta_b[k] for k in keys) and not same_source:
        print("both directories come from one source tree, commit and diff; pass --same-source")
        return 2
    a = json.loads((dir_a / "pins.json").read_text())
    b = json.loads((dir_b / "pins.json").read_text())
    problems = list(diff_leaves(a, b))
    for line in problems[:50]:
        print(line)
    print(f"{len(problems)} differing leaves over {len(set(a) | set(b))} entries")
    return 1 if problems else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    w = sub.add_parser("write")
    w.add_argument("--out", type=Path, required=True)
    w.add_argument("--only", nargs="*")
    lister = sub.add_parser("list")
    lister.add_argument("--only", nargs="*")
    c = sub.add_parser("compare")
    c.add_argument("dir_a", type=Path)
    c.add_argument("dir_b", type=Path)
    c.add_argument("--same-source", action="store_true")
    args = parser.parse_args()
    if args.command == "list":
        for key, _ in entries(args.only):
            print(key)
        return 0
    if args.command == "write":
        return write(args.out, args.only)
    return compare(args.dir_a, args.dir_b, args.same_source)


if __name__ == "__main__":
    sys.exit(main())
