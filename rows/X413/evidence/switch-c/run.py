import sys
import tempfile
import time
import warnings
from pathlib import Path

import pytest
from tests.unit.test_documentation_runtime import (
    ROOT,
    TUTORIALS,
    _one_native_thread,
    _run_notebook,
    refit_cells,
)


def visit(k, v, n=0):
    if n > 4 or id(v) in seen:
        return
    seen.add(id(v))
    if isinstance(v, dict):
        for a, b in v.items():
            visit(f"{k}.{a}", b, n + 1)
    elif type(v).__module__.startswith("cleverly"):
        if hasattr(v, "cautions") and isinstance(v.cautions, tuple):
            print(
                k,
                [
                    (c.code, c.where, round(c.count, 5) if c.count is not None else "-")
                    for c in v.cautions
                ],
            )
        for a in (
            "estimates",
            "estimate",
            "band",
            "simultaneous",
            "bootstrap",
            "coefficients",
            "components",
        ):
            if a == "estimate" and hasattr(v, "estimates"):
                continue
            if hasattr(v, a):
                visit(f"{k}.{a}", getattr(v, a), n + 1)


for p in sorted(TUTORIALS):
    if (
        p.suffix != ".ipynb"
        or "twins" in p.stem
        or (sys.argv[1:] and p.stem not in sys.argv)
    ):
        continue
    start = time.monotonic()
    seen = set()
    print("START", p.stem, flush=True)
    try:
        with (
            tempfile.TemporaryDirectory() as tmp,
            pytest.MonkeyPatch.context() as mp,
            _one_native_thread(),
            warnings.catch_warnings(),
        ):
            warnings.simplefilter("ignore")
            ns = _run_notebook(
                str(p.relative_to(ROOT)), Path(tmp), mp, skip=refit_cells(p)
            )
            for k, v in ns.items():
                visit(k, v)
    except (
        ValueError,
        TypeError,
        AttributeError,
        RuntimeError,
        pytest.fail.Exception,
    ) as e:
        print("ERROR", str(e)[:250])
    print("END", p.stem, round(time.monotonic() - start, 2), flush=True)
