"""Measure one worker per registration. Stop before dispatch. Resume by slug."""

import csv
import gc
import inspect
import time
import warnings
from pathlib import Path

from tests.studies.evidence import replication as rep
from tests.studies.evidence.registry import registered

here = Path(__file__).parent
out = here / "cost.csv"
if not out.exists():
    out.write_text("slug,module,cell,cpu,wall,result\n", newline="")
done = {x["slug"] for x in csv.DictReader(out.open())}


class Done(BaseException):
    pass


def one(keys, fit_one, **kw):
    global cell
    k = keys[0]
    cell = kw["cell_of"](k)
    draw = kw.get("draw")
    result = fit_one(k, draw(k) if draw else None)
    if kw.get("validate"):
        error = kw["validate"](result)
        if error:
            raise ValueError(error)
    assert result is not None
    raise Done


rep.fit_replicates = one
warnings.simplefilter("ignore")
for s in registered()[:77]:
    if s.slug in done or not s.property_cells:
        continue
    gc.collect()
    cell = ""
    start, wall = time.process_time(), time.perf_counter()
    try:
        m = s.properties()
        fn = getattr(m, "generate_property_rows", None)
        if not fn or not any(
            x in inspect.getsource(m)
            for x in ("fit_properties(", "fit_property_rows(", "sampling_batches(")
        ):
            status = "adapter"
        else:
            names = inspect.signature(fn).parameters
            kwargs = {k: 1 for k in ("budget", "replicates", "cap") if k in names}
            if "budget" in kwargs:
                kwargs.pop("replicates", None)
            fn(n_jobs=1, **kwargs)
            status = "no hook"
    except Done:
        status = "ok"
    except Exception as exc:  # noqa: BLE001 - record the failure class
        status = type(exc).__name__
        print(s.slug, status, str(exc)[:120], flush=True)
    with out.open("a", newline="") as file:
        csv.writer(file, lineterminator="\n").writerow(
            [
                s.slug,
                s.properties_module.split(".")[-1],
                cell,
                round(time.process_time() - start, 4),
                round(time.perf_counter() - wall, 4),
                status,
            ]
        )
