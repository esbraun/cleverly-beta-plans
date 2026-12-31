"""Extra timing cases for wrappers, specialized loops and empty adapters."""

import csv
import gc
import importlib
import inspect
import sys
import time
import warnings
from pathlib import Path

from tests.studies.evidence import replication as rep

here = Path(__file__).parent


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
out = here / "special.csv"
if not out.exists():
    out.write_text("slug,module,cell,cpu,wall,result\n", newline="")
done = {x["slug"] for x in csv.DictReader(out.open()) if x["result"] in ("ok", "empty")}
for row in csv.DictReader((here / "registry.csv").open()):
    name = row["module"]
    slug = row["slug"]
    if slug in done:
        continue
    source = (Path("tmle/tests/studies") / (name + ".py")).read_text(encoding="utf8")
    if (
        row["cells"] != "0"
        and any(
            x in source
            for x in ("fit_properties(", "fit_property_rows(", "sampling_batches(")
        )
        and slug not in sys.argv
    ):
        continue
    cell = ""
    gc.collect()
    start, wall = time.process_time(), time.perf_counter()
    try:
        m = importlib.import_module("tests.studies." + name)
        status = "ok"
        if slug == "survival-ctmle":
            cell = next(iter(m.study.REPORTED_SCENARIOS))
            assert m._fit(cell, 0)
        elif row["cells"] == "0":
            assert m.generate_property_rows(n_jobs=1).empty
            status = "empty"
        elif name == "learner_assessment_reassignment_properties":
            a = m.study.ARMS[0]
            cell = a.name
            assert m._reading_rows(cell, m.study.run_sample(a, 0), a.count)
        elif not hasattr(m, "generate_property_rows"):
            study = m.study
            opts = {}
            if hasattr(study, "S_L3"):
                opts["spec"] = study.S_L3
                study = study.designs
            k = study.keys(**opts)[0]
            cell = str(k)
            x = study.key_rows(k, stream="property", replicates=1, **opts)
            assert len(x)
            print(slug, len(x), len(x.attrs.get("lost", [])), flush=True)
        else:
            fn = m.generate_property_rows
            params = inspect.signature(fn).parameters
            kw = {"budget": 2} if "budget" in params else {}
            fn(n_jobs=1, **kw)
            status = "no hook"
    except Done:
        status = "ok"
    except Exception as e:  # noqa: BLE001 - record the failure class
        print(slug, str(e)[:150], flush=True)
        status = type(e).__name__
    with out.open("a", newline="") as file:
        csv.writer(file, lineterminator="\n").writerow(
            [
                slug,
                name,
                cell,
                round(time.process_time() - start, 4),
                round(time.perf_counter() - wall, 4),
                status,
            ]
        )
