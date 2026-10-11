"""Scan every primary replication of a study: failures, and fits that kept a separated iterate."""

from __future__ import annotations

import importlib
import sys
import warnings

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from joblib import Parallel, delayed  # noqa: E402

from tests.studies.evidence.seeds import replicate_seed  # noqa: E402
from tests.studies.fractional_glm import QuasiBinomialSeparationWarning  # noqa: E402

MODULE = sys.argv[1]


def one(replicate: int) -> list[str]:
    study = importlib.import_module(MODULE)
    out = []
    for scenario in study.STUDY.scenarios:
        frame, _ = study.draw_scenario(scenario, study.STUDY.n, replicate)
        seed = replicate_seed(study.STUDY, scenario, replicate)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                study.fit(scenario, frame)
            except Exception as error:  # noqa: BLE001
                out.append(f"FAIL {scenario} replicate {replicate} seed {seed}: {error}")
                continue
        separated = sum(issubclass(w.category, QuasiBinomialSeparationWarning) for w in caught)
        if separated:
            out.append(f"SEPARATED {scenario} replicate {replicate} seed {seed}: {separated} fit(s)")
    return out


if __name__ == "__main__":
    study = importlib.import_module(MODULE)
    results = Parallel(n_jobs=15, batch_size=4)(
        delayed(one)(r) for r in range(study.STUDY.replicates)
    )
    lines = [line for chunk in results for line in chunk]
    print(
        f"{MODULE}: {sum(l.startswith('FAIL') for l in lines)} failures, "
        f"{sum(l.startswith('SEPARATED') for l in lines)} replications with a separated fit",
        flush=True,
    )
    for line in lines:
        print(line, flush=True)
