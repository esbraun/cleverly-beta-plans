"""The sizing pilot of ``working-model-few-events``: half of every sample, on the pilot's own root.

Usage: ``python pilot.py OUT [CELL ...]`` with ``PYTHONPATH=src:.`` in a cleverly-tmle checkout. Resumable: one
pickle per block of 250 replicates. The pilot is no part of the evidence.
"""

import os
import sys
import time
from pathlib import Path

import pandas as pd
from joblib import Parallel, delayed

BLOCK = 250


def block(name, start, stop, out):
    from tests.studies import working_model_few_events as study
    from tests.studies import working_model_few_events_properties as properties

    path = Path(out) / f"{name}-{start:06d}.pkl"
    if path.exists():
        return
    began = time.time()
    rows = [
        row
        for index in range(start, stop)
        for row in properties._fit((name, index, stop, study.PILOT_SEED), None)
    ]
    frame = pd.DataFrame(rows, columns=properties.COLUMNS)
    frame.attrs["seconds"] = time.time() - began
    frame.to_pickle(path.with_suffix(".tmp"))
    os.replace(path.with_suffix(".tmp"), path)


def main(out):
    from tests.studies import working_model_few_events as study

    only = sys.argv[2:]
    sizes = {
        name: cell.replicates if cell.loss_limit is not None else cell.replicates // 2
        for name, cell in study.CELLS.items()
    } | dict.fromkeys(study.THIN_CELLS, 20_000)
    blocks = [
        (name, start, min(start + BLOCK, size))
        for name, size in sizes.items()
        if not only or name in only
        for start in range(0, size, BLOCK)
    ]
    Parallel(4)(delayed(block)(*item, out) for item in blocks)


if __name__ == "__main__":
    main(sys.argv[1])
