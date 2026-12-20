"""Inspect public warnings on independent fixed examples, without coverage scoring."""
import json
from pathlib import Path
import subprocess
import sys
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plus_pilot import generate, solve


def emit(**fields):
    print(json.dumps(fields, sort_keys=True, allow_nan=False), flush=True)


def main():
    pin = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    assert pin == sys.argv[1]
    emit(event="start", plans=pin, index=712712)
    errors = []
    for cell in ("w25", "w125", "w250", "strong", "larger", "sites13", "flat", "sites26"):
        draw = generate(cell, 0, 712712)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                result = solve(draw)
                estimate = result["ate"]
                summary = str(result.summary())
                full = str(result.summary(detail="full"))
                table = result.to_frame()
                emit(event="display", cell=cell, seed=draw[-1], fit_seed=draw[4],
                     nuisance_classes=[type(learner).__name__ for learner in draw[2:4]],
                     support=estimate.support.label, row=estimate.support.row,
                     reason=estimate.support.reason, limits=estimate.support.limits,
                     inference=estimate.inference, short=summary, full=full,
                     frame=table.to_string(index=True, max_colwidth=None),
                     fit_and_display_warnings=[[w.category.__name__, str(w.message)] for w in caught])
            except Exception as exc:
                errors.append(cell)
                emit(event="error", cell=cell, kind=type(exc).__name__, message=str(exc),
                     warnings=[[w.category.__name__, str(w.message)] for w in caught])
    emit(event="complete", errors=errors)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
