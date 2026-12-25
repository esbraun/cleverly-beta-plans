"""Reviewer's probe: which registered property cells still return their fits.

Usage: cell_probe.py LIBRARY MODULE DRAWS OUT.jsonl WORKERS [CELL_TEXT]
MODULE is mar_drtmle_properties, multi_arm_mar_drtmle_properties, composite_drtmle_properties
or projection_methods_properties. It fits the first DRAWS draws of each cell with the module's
own draw and fit. CELL_TEXT keeps the cells whose name contains it. NOGATE=1 turns the
displacement ratio check off. Set the BLAS thread variables to 1.
"""

import collections
import importlib
import json
import os
import sys
import warnings
from multiprocessing import get_context

LIBRARY, MODULE, DRAWS, OUT, WORKERS = sys.argv[1:6]
TEXT = sys.argv[6] if len(sys.argv) > 6 else ""
sys.path[:0] = [LIBRARY + "/src", LIBRARY]
PROJECTION = MODULE.startswith("projection")


def name(key):
    return key[0] if PROJECTION else "/".join((key[0][0], key[0][1], key[0][6]))


def keys():
    seen, out = collections.Counter(), []
    module = importlib.import_module("tests.studies." + MODULE)
    for key in module.payloads(int(DRAWS)) if PROJECTION else module._payloads():
        cell = name(key)
        if TEXT in cell and seen[cell] < int(DRAWS):
            seen[cell] += 1
            out.append(key)
    return out


def fit(module, key):
    if PROJECTION:
        return module._replicate(*key, module._draw(*key))
    if MODULE.startswith("multi"):
        return module._fit_replication(key[0])
    key = key if MODULE.startswith("mar") else key[0]
    return module._fit_replication(key, module._draw(key))


def job(key):
    import cleverly

    warnings.simplefilter("ignore")
    assert cleverly.__file__.startswith(LIBRARY)
    if os.environ.get("NOGATE"):
        from cleverly.fluctuation import _treatment_path as path

        if not hasattr(path, "_gated"):
            path._gated = path._displacement

            def ungated(*args):
                ratio, failure = path._gated(*args)
                return ratio, None if str(failure).startswith(
                    "treatment_ratio"
                ) else failure

            path._displacement = ungated
    module = importlib.import_module("tests.studies." + MODULE)
    row = {"cell": name(key), "key": str(key)}
    try:
        rows = fit(module, key)
    except cleverly.CleverlyError as error:
        record = getattr(error, "record", None)
        detail = record.detail if record else {}
        where = [str(detail.get(k)) for k in ("component", "equation", "step", "stage")]
        return row | {
            "reason": record.reason if record else str(error)[:150],
            "where": where,
        }
    return row | {
        "fit": [
            [str(r["cell"]), float(r["estimate"]), float(r["std_error"])] for r in rows
        ]
    }


if __name__ == "__main__":
    counts = collections.defaultdict(collections.Counter)
    with get_context("spawn").Pool(int(WORKERS)) as pool, open(OUT, "a") as stream:
        for row in pool.imap_unordered(job, keys()):
            stream.write(json.dumps(row) + "\n")
            stream.flush()
            counts[row["cell"]][row.get("reason", "returned")] += 1
    for cell, count in sorted(counts.items()):
        print(cell, dict(count))
