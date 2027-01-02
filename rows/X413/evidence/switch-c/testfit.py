import sys
import tempfile
import time
import traceback
import warnings
from pathlib import Path

import pytest
from tests.unit.test_documentation_runtime import (
    ROOT,
    TUTORIALS,
    _one_native_thread,
    _run_notebook,
    callback,
    refit_cells,
    refuse_network,
)

for p in sorted(TUTORIALS):
    if (
        p.suffix != ".ipynb"
        or "twins" in p.stem
        or (sys.argv[1:] and p.stem not in sys.argv)
    ):
        continue
    start = time.monotonic()
    print("START", p.stem, flush=True)
    try:
        with (
            tempfile.TemporaryDirectory() as tmp,
            pytest.MonkeyPatch.context() as mp,
            _one_native_thread(),
            warnings.catch_warnings(),
        ):
            refuse_network(mp)
            warnings.simplefilter("ignore")
            ns = _run_notebook(
                str(p.relative_to(ROOT)), Path(tmp), mp, skip=refit_cells(p)
            )
            print("RAN", p.stem, round(time.monotonic() - start, 2))
            for k, v in ns.items():
                if (
                    not isinstance(v, type)
                    and type(v).__module__.startswith("cleverly")
                    and isinstance(getattr(v, "estimates", None), dict)
                ):
                    for n, e in v.estimates.items():
                        if getattr(e, "cautions", None):
                            print(
                                k,
                                n,
                                [(c.code, c.where, c.count) for c in e.cautions],
                            )
            callback(p.stem)(ns)
            print("PASS", p.stem)
    except (
        AssertionError,
        KeyError,
        ValueError,
        TypeError,
        AttributeError,
        RuntimeError,
        pytest.fail.Exception,
    ):
        traceback.print_exc(limit=4)
    print("END", p.stem, round(time.monotonic() - start, 2), flush=True)
