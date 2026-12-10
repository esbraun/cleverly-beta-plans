"""X167-F1 change 8 (b): same-machine A/B of the joint fit, pin 4b50873d against the branch.

Run from a cleverly-tmle checkout (the pin or the branch) with that checkout's venv:

    OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
    python <plans>/rows/X167/fixes/F1/ab/ab.py --study g63|sd --draws 4 \
        --budget default|build|forced --label <run label> --out <scratch dir>

For each of the first ``--draws`` primary replicates of the study it draws the frame and fits
the primary arm (G63 ``J``, S-d ``JS``) exactly as the study's ``_replicate`` does, captures every
``fit_networks`` return, and writes ``<out>/<label>-<study>.json`` (estimates as float hex, each
fold network's n_epochs, best_epoch, both loss tuples as float hex, a SHA-256 of every
state_dict array, the held-out predictions' digest, wall time per fit) and
``<out>/<label>-<study>-states.npz`` (the state arrays, for max-difference reporting only).

``--budget forced`` (branch only) patches ``_build_rows`` to 23 rows and ``_forward_rows`` to 64
rows (plan amendment A2: the build chunk small and not dividing n, the forward chunk a power of
two). ``--budget build`` patches only ``_build_rows`` (23 rows) and leaves the forward chunk at the
default, so a forced-budget difference can be split into build-side and forward-side parts (the
forward rows also set the loss-evaluation chunk). Folds run with the estimator's default ``n_jobs=1``, so the patches hold.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, os.getcwd())

from cleverly.longitudinal import joint as joint_module  # noqa: E402


def _sha(array: object) -> str:
    a = np.ascontiguousarray(np.asarray(array))
    return hashlib.sha256(str((a.dtype.str, a.shape)).encode() + a.tobytes()).hexdigest()


def _hex(values: object) -> list[str]:
    return [float(v).hex() for v in values]


def _network_record(network: object, prefix: str, states: dict[str, np.ndarray]) -> dict:
    networks = [network, *getattr(network, "members_", ())]
    out = []
    for m, net in enumerate(networks):
        record = net.training_record
        state = {k: np.asarray(v) for k, v in sorted(net.state_.items())}
        for k, v in state.items():
            states[f"{prefix}/m{m}/{k}"] = v
        out.append(
            {
                "n_epochs": net.n_epochs_,
                "best_epoch": net.best_epoch_,
                "train_loss": None if record is None else _hex(record.train_loss),
                "validation_loss": None if record is None else _hex(record.validation_loss),
                "state_sha256": {k: _sha(v) for k, v in state.items()},
            }
        )
    return {"members": out}


def _predictions_digest(predictions: object) -> dict[str, str]:
    fields = getattr(predictions, "__dataclass_fields__", {})
    return {
        name: _sha(getattr(predictions, name))
        for name in sorted(fields)
        if isinstance(getattr(predictions, name), np.ndarray)
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study", choices=("g63", "sd"), required=True)
    parser.add_argument("--draws", type=int, default=4)
    parser.add_argument("--budget", choices=("default", "build", "forced"), default="default")
    parser.add_argument("--label", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    if args.study == "g63":
        from tests.studies import deep_ltmle_crossfit as study

        arm = "J"
    else:
        from tests.studies import deep_ltmle_stack as study

        arm = "JS"

    if args.budget in ("build", "forced"):
        from cleverly.learners.torch import transformer as transformer_module

        if not hasattr(transformer_module, "_build_rows"):
            raise SystemExit("--budget forced needs the branch (no _build_rows at this commit)")
        transformer_module._build_rows = lambda tokens: 23
        if args.budget == "forced":
            transformer_module._forward_rows = lambda spec: 64

    captured: list = []
    original = joint_module.fit_networks

    def capture(*a: object, **k: object) -> object:
        fitted = original(*a, **k)
        captured.append(fitted)
        return fitted

    joint_module.fit_networks = capture
    states: dict[str, np.ndarray] = {}
    draws = []
    for replicate in range(args.draws):
        captured.clear()
        frame, _ = study.draw_scenario(study.SCENARIO, study.PRIMARY_N, replicate)
        start = time.perf_counter()
        result = study.fit_arm(arm, frame, study.fit_seed(replicate))
        seconds = time.perf_counter() - start
        calls = []
        for c, fitted in enumerate(captured):
            folds = []
            for f, (train, test, network, predictions) in enumerate(fitted):
                prefix = f"r{replicate}/c{c}/f{f}"
                folds.append(
                    {
                        "train_sha256": _sha(train),
                        "test_sha256": _sha(test),
                        "network": _network_record(network, prefix, states),
                        "predictions_sha256": _predictions_digest(predictions),
                    }
                )
            calls.append(folds)
        estimates = {
            name: {"psi": float(e.psi).hex(), "variance": float(e.variance).hex()}
            for name, e in sorted(result.estimates.items())
        }
        draws.append(
            {"replicate": replicate, "seconds": seconds, "estimates": estimates, "fits": calls}
        )
        print(f"{args.label} {args.study} replicate {replicate}: {seconds:.1f} s", flush=True)

    head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout
    record = {
        "label": args.label,
        "study": args.study,
        "budget": args.budget,
        "commit": head.strip(),
        "machine": platform.processor() or platform.machine(),
        "cpu": next(
            (ln.split(":", 1)[1].strip() for ln in open("/proc/cpuinfo") if "model name" in ln),
            "",
        ),
        "torch": __import__("torch").__version__,
        "draws": draws,
    }
    (args.out / f"{args.label}-{args.study}.json").write_text(json.dumps(record, indent=1))
    np.savez_compressed(args.out / f"{args.label}-{args.study}-states.npz", **states)


if __name__ == "__main__":
    main()
