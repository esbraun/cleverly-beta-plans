"""Compare registry and floating-point outputs from two checkout roots."""

import runpy
import sys
from itertools import product
from pathlib import Path


def results(root):
    ns = runpy.run_path(str(Path(root) / "src/cleverly/learners/_cost.py"))
    yield repr(ns["COSTS"])
    for key, n, shape, pi, k, screen in product(
        ns["COSTS"],
        [500, 5000, 90000],
        [(1.0, 2.0, 3.0, 4.0), (5.5, 0.0, 12.0, 2.0)],
        [0.02, 0.2, 0.5],
        [1, 2, 3, 4, 8],
        [False, True],
    ):
        answer = ns["fit_seconds"](
            *key, n, shape, threads=k, prevalence=pi, screened=screen
        )
        yield (
            (answer[0].hex(), answer[1].hex(), answer[2])
            if isinstance(answer, tuple)
            else repr(answer)
        )


before, after = (list(results(root)) for root in sys.argv[1:])
assert before == after
print("registry and", len(after) - 1, "prices or refusals identical")
