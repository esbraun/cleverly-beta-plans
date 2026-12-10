"""X164-F5 footprint dry run (scratch; not committed).

Refits replicates 0-4 of every property cell and primary scenario of each study in the plan's
footprint lists (section 3: the default bound at any n, and the explicit ``(0.01, 1)`` studies),
through each study's own keys and committed seeds (captured as the asymmetric refit and the band
rerun capture them: nothing is fitted during capture).

Inside every worker it records

* each cumulative mechanism the fit builds (every :class:`RegimenFit`), per regimen and horizon:
  the smallest fitted cumulative probability before the bound on the scored rows (``min_g``),
  the share of scored rows below 0.01 (``clip_old``), the share the fit's own bound moved
  (``clip_bound``) and that bound as the smallest bounded value among the moved rows
  (``bound``);
* the ``inference`` status of every :class:`ParameterEstimate` built, matched to each written row
  by its estimate;
* each written row's estimate and SE against the committed artifact row (``d_est``, ``d_se``).

Run it from a tree (``PYTHONPATH=src:.``) with ``--label pr`` on the PR head and, with the same
script copied in, ``--label main`` on the merge base; ``summarize`` then joins the two. The
verdicts, first match wins:

* **failed**: a key failed under the PR.
* **moves**: a mechanism has ``min_g < 0.0125`` (0.01 x 1.25), or a row's status differs from
  main's, or a row's estimate or SE differs from main's by more than the replay tolerance
  (``1e-9 x max(1, |main|)``, ``band_rerun.REPLAY_TOLERANCE``), or a PR row has no main row.
  Without a main run, any row that takes ``truncated_cumulative_plugin`` (the only status F5
  adds) is a move.
* **needs-main**: nothing moved, but there is no main run, so the estimates and statuses were
  never compared. Not a pass.
* **no-mechanism**: nothing moved against main, but no fit built a :class:`RegimenFit`, so the
  ``min_g`` reading is vacuous. It counts only with a stated reason in
  :data:`NO_MECHANISM_REASONS` (why the study's fits never reach the cumulative bound); without
  one, ``reason`` says ``MISSING``.
* **borderline**: nothing moved, but the smallest ``min_g`` is in ``[0.0125, 0.03)`` and fewer
  than :data:`BORDERLINE_REPLICATES` replicates were fitted: five cannot bound ``min_g`` over the
  full run. Refit with ``--replicates 50`` into a separate ``--output`` (or extrapolate the
  per-key minimum, saying how) and summarize that.
* **unmoved**: none of the above. Exact identity per key needs only ``min_g >= 0.01``; the 1.25
  margin covers the replicates not fitted.

    python -m tests.studies.f5_dry_run fit [SLUG ...] --label pr --output DIR [--jobs N]
        [--replicates R]
    python -m tests.studies.f5_dry_run summarize --output DIR

A rerun into the same ``--output`` resumes: a study with ``<label>/<slug>/done.json`` is
skipped, and the keys of a partial study resume from ``--output/cache``.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import sys
import time
import traceback
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

#: The plan's footprint lists (section 3), as registered slugs.
EXPLICIT = (
    "sequential-baselines",
    "longitudinal-incremental",
    "longitudinal-incremental-dropout",
    "survival-dr-tmle",
    "option-ratio-trim-hazard",
    "categorical-incremental",
    "longitudinal-repeated-crossfit",
)
DEFAULT_SMALL = (
    "continuous-time-longitudinal",
    "deep-ltmle-stack",
    "learned-regimen-ltmle",
    "learned-regimen-ltmle-three-node",
    "learned-regimen-ltmle-three-node-adaptive",
    "point-treatment-survival",
    "point-treatment-survival-crossfit",
    "point-survival-hazard",
    "point-survival-curve",
    "point-survival-curve-crossfit",
    "point-treatment-survival-policies",
    "refuter-calibration-band",
    "refuter-calibration-longitudinal",
    "replicate-weight-ltmle",
    "structural-nested-mean",
    "survival-ctmle",
    "blip-projection-ladder",
    "option-stopping-ltmle",
    "point-mtp-tuning",
)
DEFAULT_LARGE = (
    "parametric-gformula",
    "blip-projection",
    "hazard-msm",
    "hazard-time-varying",
    "hazard-time-varying-multinode",
)
FOOTPRINT = (*DEFAULT_LARGE, *EXPLICIT, *DEFAULT_SMALL)

REPLICATES = 5
OLD_BOUND = 0.01
MARGIN = 1.25
#: ``min_g`` below this (and at or above the margin) is borderline at :data:`REPLICATES`.
BORDERLINE = 0.03
#: The replicates a borderline study is refitted on before it can read unmoved.
BORDERLINE_REPLICATES = 50
#: Main against PR, on estimate and SE, as ``band_rerun.REPLAY_TOLERANCE``.
REPLAY_TOLERANCE = 1e-9
#: Why a study whose fits build no :class:`RegimenFit` cannot be moved by F5, by slug. Fill in
#: from the code path the study's fits take before its no-mechanism verdict counts.
NO_MECHANISM_REASONS: dict[str, str] = {}
NEW_STATUS = "truncated_cumulative_plugin"
MATCH_TOLERANCE = 1e-10

# ---------------------------------------------------------------------------- recorder

_MECH: list[dict[str, Any]] = []
_EST: list[dict[str, Any]] = []
_INSTALLED = [False]


def _mechanism(fit: Any) -> list[dict[str, Any]]:
    raw_all = np.asarray(fit.cumulative_unbounded, dtype=float)
    bounded_all = np.asarray(fit.cumulative, dtype=float)
    try:
        nodes = [
            (int(node.time), np.asarray(node.trained_on, dtype=bool)) for node in fit.scored_nodes
        ]
        scope = "scored"
    except Exception:
        nodes = [(t, raw_all[:, t - 1] > 0) for t in range(1, raw_all.shape[1] + 1)]
        scope = "positive"
    regimen = fit.regimen
    label = str(getattr(regimen, "label", getattr(regimen, "name", regimen)))
    clip_old = clip_bound = 0.0
    min_g, bound, rows_seen = math.inf, math.inf, 0
    for t, rows in nodes:
        if rows.shape[0] != raw_all.shape[0] or not rows.any():
            continue
        raw = raw_all[rows, t - 1]
        bounded = bounded_all[rows, t - 1]
        moved = bounded > raw * (1 + 1e-12) + 1e-300
        rows_seen += int(rows.sum())
        min_g = min(min_g, float(np.min(raw)))
        clip_old = max(clip_old, float(np.mean(raw < OLD_BOUND)))
        clip_bound = max(clip_bound, float(np.mean(moved)))
        if moved.any():
            bound = min(bound, float(np.min(bounded[moved])))
    if not rows_seen:
        return []
    return [
        {
            "regimen": label,
            "horizon": int(getattr(fit, "horizon", -1)),
            "cause": str(getattr(fit, "cause", None)),
            "scope": scope,
            "n": int(raw_all.shape[0]),
            "min_g": min_g,
            "clip_old": clip_old,
            "clip_bound": clip_bound,
            "bound": bound if math.isfinite(bound) else math.nan,
        }
    ]


def install() -> None:
    """Record every cumulative mechanism and parameter estimate built in this process."""
    if _INSTALLED[0]:
        return
    from cleverly.inference.influence import ParameterEstimate
    from cleverly.longitudinal.sequential import RegimenFit

    regimen_init = RegimenFit.__init__
    estimate_init = ParameterEstimate.__init__

    def regimen_logged(self: Any, *args: Any, **kwargs: Any) -> None:
        regimen_init(self, *args, **kwargs)
        with contextlib.suppress(Exception):  # the recorder never changes a fit
            _MECH.extend(_mechanism(self))

    def estimate_logged(self: Any, *args: Any, **kwargs: Any) -> None:
        estimate_init(self, *args, **kwargs)
        with contextlib.suppress(Exception):
            _EST.append({"psi": float(self.psi), "inference": str(self.inference)})

    RegimenFit.__init__ = regimen_logged  # type: ignore[method-assign]
    ParameterEstimate.__init__ = estimate_logged  # type: ignore[method-assign]
    _INSTALLED[0] = True


@dataclass(frozen=True)
class Recorded:
    """A study worker whose value is its rows, its mechanisms and its estimates' statuses."""

    fit_one: Callable[[Any, Any], Any]
    rows_at: int | None

    def __call__(self, key: Any, drawn: Any) -> dict[str, Any]:
        from tests.studies.evidence import band_rerun

        install()
        del _MECH[:], _EST[:]
        started = time.perf_counter()
        try:
            value = self.fit_one(key, drawn)
            rows = band_rerun.rows_of(value, self.rows_at)
            error, trace = None, ""
        except Exception as exc:  # every failure is reported, none stops the run
            rows, error, trace = (
                [],
                f"{type(exc).__name__}: {exc}",
                traceback.format_exc(limit=8),
            )
        out = {
            "rows": rows,
            "mechanisms": list(_MECH),
            "estimates": list(_EST),
            "seconds": time.perf_counter() - started,
            "error": error,
            "trace": trace,
        }
        del _MECH[:], _EST[:]
        return out


# ---------------------------------------------------------------------------- driver


def _status(psi: float, estimates: Sequence[dict[str, Any]]) -> str:
    found = [
        e["inference"]
        for e in estimates
        if math.isfinite(psi) and abs(e["psi"] - psi) <= MATCH_TOLERANCE * max(1.0, abs(psi))
    ]
    return "+".join(sorted(set(found))) if found else ""


def run_study(
    slug: str, *, label: str, output: Path, jobs: int, replicates: int = REPLICATES
) -> dict[str, Any]:
    from tests.studies.evidence import asymmetric_refit as ar
    from tests.studies.evidence import band_rerun, replication

    band_rerun.require_threads()
    record = band_rerun.record_for(slug)
    target = output / label / slug
    target.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    jobs_list = [*ar.capture_properties(record), *ar.capture_primary(record)]
    committed = ar.committed_rows(record)
    rows_out: list[dict[str, Any]] = []
    mech_out: list[dict[str, Any]] = []
    errors: list[str] = []
    fitted = 0
    seconds = 0.0
    for job in jobs_list:
        job.selected = ar.select(job, replicates=replicates)
        if not job.selected:
            continue
        outcomes = replication.fit_replicates(
            [job.keys[i] for i in job.selected],
            Recorded(job.fit_one, job.rows_at),
            n_jobs=jobs,
            label=f"f5dry-{label}-{job.phase}-{job.label}",
            implementation=record.implementation,
            cell_of=job.cell_of,
            replicate_of=job.replicate_of,
            draw=job.draw,
            seed_of=job.seed_of,
            checkpoint=output / "cache" / label / slug,
        )
        for position, value in zip(job.selected, outcomes.fitted, strict=False):
            if value is None:
                errors.append(
                    f"{job.phase}/{job.label}#{position}: no value (draw or harness failure)"
                )
                continue
            fitted += 1
            seconds += float(value["seconds"])
            key_id = f"{job.phase}/{job.label}#{position}"
            if value["error"]:
                errors.append(f"{key_id}: {value['error']}\n{value['trace']}")
                continue
            key_min = min((m["min_g"] for m in value["mechanisms"]), default=math.nan)
            for m in value["mechanisms"]:
                cell = str(job.cell_of(job.keys[position]))
                replicate = int(job.replicate_of(job.keys[position]))
                mech_out.append({"key": key_id, "cell": cell, "replicate": replicate, **m})
            for row in value["rows"]:
                if job.phase == "property" and row.get("role", "positive") != "positive":
                    continue
                group = ar._group(job.phase, row)
                replicate = int(row["replicate"])
                estimate, se = (
                    ar._float(row.get("estimate")),
                    ar._float(row.get("std_error")),
                )
                before = committed.get((job.phase, group, replicate))
                rows_out.append(
                    {
                        "key": key_id,
                        "phase": job.phase,
                        "group": group,
                        "replicate": replicate,
                        "estimate": estimate,
                        "std_error": se,
                        "committed_estimate": math.nan if before is None else before[0],
                        "committed_std_error": math.nan if before is None else before[1],
                        "d_est": math.nan if before is None else estimate - before[0],
                        "d_se": math.nan if before is None else se - before[1],
                        "status": _status(estimate, value["estimates"]),
                        "key_min_g": key_min,
                        "mechanisms": len(value["mechanisms"]),
                    }
                )
    pd.DataFrame(rows_out).to_csv(target / "rows.csv", index=False, float_format="%.17g")
    pd.DataFrame(mech_out).to_csv(target / "mechanisms.csv", index=False, float_format="%.17g")
    if errors:
        (target / "errors.txt").write_text("\n\n".join(errors), encoding="utf-8")
    summary = {
        "study": slug,
        "label": label,
        "n": record.n,
        "replicates": replicates,
        "keys_fitted": fitted,
        "rows": len(rows_out),
        "mechanisms": len(mech_out),
        "failed_keys": len(errors),
        "cpu_seconds_fit": round(seconds, 1),
        "wall_seconds": round(time.perf_counter() - started, 1),
        "jobs": jobs,
    }
    (target / "done.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def _read(path: Path) -> pd.DataFrame:
    try:
        return pd.read_csv(path, keep_default_na=False, na_values=[""])
    except (FileNotFoundError, pd.errors.EmptyDataError):
        return pd.DataFrame()


def summarize(output: Path) -> pd.DataFrame:
    """One line per study fitted under ``pr``: the verdict, and what decided it."""
    out = []
    for done in sorted((output / "pr").glob("*/done.json")):
        slug = done.parent.name
        info = json.loads(done.read_text())
        rows = _read(done.parent / "rows.csv")
        mech = _read(done.parent / "mechanisms.csv")
        main_rows = _read(output / "main" / slug / "rows.csv")
        min_g = float(mech["min_g"].min()) if len(mech) else math.nan
        low = int((mech["min_g"] < OLD_BOUND * MARGIN).sum()) if len(mech) else 0
        new_status = (
            int(rows["status"].fillna("").astype(str).str.contains(NEW_STATUS).sum()) if len(rows) else 0
        )
        status_basis = "fallback"
        status_moved = new_status
        drift = unmatched = 0
        main_d_est = main_d_se = math.nan
        if len(main_rows):
            status_basis = "main"
            keys = ["phase", "group", "replicate"]
            joined = rows.merge(main_rows, on=keys, how="left", suffixes=("", "_main"),
                                indicator=True)  # fmt: skip
            unmatched = int((joined["_merge"] != "both").sum())
            joined = joined.loc[joined["_merge"] == "both"]
            # An empty status reads back as NaN, and under pandas 3 ``astype(str)`` keeps NaN, so
            # NaN != NaN would count every unmatched-estimate row as a move: blank both first.
            status_moved = int(
                (
                    joined["status"].fillna("").astype(str)
                    != joined["status_main"].fillna("").astype(str)
                ).sum()
            )
            off = pd.Series(False, index=joined.index)
            for column in ("estimate", "std_error"):
                gap = (joined[column] - joined[f"{column}_main"]).abs()
                line = REPLAY_TOLERANCE * joined[f"{column}_main"].abs().clip(lower=1.0)
                # NaN on one side only is drift; NaN on both is the same row.
                one_nan = joined[column].isna() ^ joined[f"{column}_main"].isna()
                off |= (gap > line) | one_nan
            drift = int(off.sum())
            if len(joined):
                main_d_est = float((joined["estimate"] - joined["estimate_main"]).abs().max())
                main_d_se = float((joined["std_error"] - joined["std_error_main"]).abs().max())
        d_est = rows["d_est"].abs().max() if len(rows) else math.nan
        d_se = rows["d_se"].abs().max() if len(rows) else math.nan
        fitted_replicates = int(info.get("replicates", REPLICATES))
        borderline = (
            len(mech) > 0 and OLD_BOUND * MARGIN <= min_g < BORDERLINE
            and fitted_replicates < BORDERLINE_REPLICATES
        )  # fmt: skip
        reason = ""
        if info["failed_keys"]:
            verdict = "failed"
        elif low or status_moved or drift or unmatched:
            verdict = "moves"
        elif status_basis != "main":
            verdict = "needs-main"
        elif not len(mech):
            verdict = "no-mechanism"
            reason = NO_MECHANISM_REASONS.get(
                slug, "MISSING: state why the study's fits build no RegimenFit"
            )
        elif borderline:
            verdict = "borderline"
            reason = (
                f"min_g {min_g:.4g} in [{OLD_BOUND * MARGIN}, {BORDERLINE}): refit "
                f"~{BORDERLINE_REPLICATES} replicates (--replicates {BORDERLINE_REPLICATES}) or "
                "extrapolate the per-key minimum"
            )
        else:
            verdict = "unmoved"
        out.append(
            {
                "study": slug,
                "n": info["n"],
                "replicates": fitted_replicates,
                "keys": info["keys_fitted"],
                "failed_keys": info["failed_keys"],
                "mechanisms": len(mech),
                "min_g": min_g,
                "mechanisms_below_margin": low,
                "max_clip_old": float(mech["clip_old"].max()) if len(mech) else math.nan,
                "max_clip_bound": float(mech["clip_bound"].max()) if len(mech) else math.nan,
                "rows_new_status": new_status,
                "status_basis": status_basis,
                "rows_status_moved": status_moved,
                "rows_off_main": drift,
                "rows_without_main": unmatched,
                "max_abs_d_est_main": main_d_est,
                "max_abs_d_se_main": main_d_se,
                "max_abs_d_est_committed": d_est,
                "max_abs_d_se_committed": d_se,
                "cpu_seconds": info["cpu_seconds_fit"],
                "verdict": verdict,
                "reason": reason,
            }
        )
    frame = pd.DataFrame(out)
    frame.to_csv(output / "summary.csv", index=False, float_format="%.6g")
    return frame


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=("fit", "summarize", "list"))
    parser.add_argument("studies", nargs="*")
    parser.add_argument("--label", choices=("pr", "main"), default="pr")
    parser.add_argument("--output", type=Path, required=False, default=Path("f5-dry-run"))
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--replicates", type=int, default=REPLICATES)
    args = parser.parse_args(argv)
    if args.stage == "list":
        print("\n".join(FOOTPRINT))
        return 0
    if args.stage == "summarize":
        with pd.option_context("display.width", 250, "display.max_columns", 30):
            print(summarize(args.output).to_string(index=False))
        return 0
    studies = args.studies or list(FOOTPRINT)
    unknown = sorted(set(studies) - set(FOOTPRINT))
    if unknown:
        print(f"not in the footprint lists: {unknown}", file=sys.stderr)
        return 2
    for slug in studies:
        if (args.output / args.label / slug / "done.json").exists():
            print(f"{slug}: done, skipped", flush=True)
            continue
        print(
            f"{slug}: fitting under {args.label} ({os.environ.get('OMP_NUM_THREADS')} thread)",
            flush=True,
        )
        print(
            json.dumps(
                run_study(
                    slug,
                    label=args.label,
                    output=args.output,
                    jobs=args.jobs,
                    replicates=args.replicates,
                )
            ),
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
