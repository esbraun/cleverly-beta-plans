"""Count primary-replication parameters of a study that take the constant-node status."""

from __future__ import annotations

import importlib
import sys
import warnings

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from joblib import Parallel, delayed  # noqa: E402

MODULE = sys.argv[1]
JOBS = int(sys.argv[2]) if len(sys.argv) > 2 else 2


def one(replicate: int) -> list[str]:
    study = importlib.import_module(MODULE)
    out = []
    for scenario in study.STUDY.scenarios:
        frame, _ = study.draw_scenario(scenario, study.STUDY.n, replicate)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = study.fit(scenario, frame)
        flagged = [n for n, e in result.estimates.items() if e.inference == "constant_node_plugin"]
        if flagged:
            out.append(f"{scenario} replicate {replicate}: {flagged}")
    return out


if __name__ == "__main__":
    study = importlib.import_module(MODULE)
    results = Parallel(n_jobs=JOBS, batch_size=8)(
        delayed(one)(r) for r in range(study.STUDY.replicates)
    )
    lines = [line for chunk in results for line in chunk]
    print(f"{MODULE}: {len(lines)} replications with a constant-node parameter", flush=True)
    for line in lines:
        print(line, flush=True)
