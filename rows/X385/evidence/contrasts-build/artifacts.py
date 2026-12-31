"""Bound memory by checking one group at a time. No study files written."""

from pathlib import Path
import gc, warnings, json
import pandas as pd
import cleverly
from tests.studies import x334_driver as driver, x334_gates as gates
from tests.studies.evidence.manifest import read_rows
from tests.unit.test_x334_registration import compare

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.filterwarnings("ignore")
for slug in (gates.HAZARD, gates.POLICY):
    record = driver.RECORDS[slug]
    specs = list(driver.cells(slug))
    assert json.loads(record.artifact("manifest.json").read_text())["configuration"][
        "fit_sets"
    ] == [vars(s) for s in specs]
    expected = pd.read_csv(record.artifact("gates.csv"))
    details = read_rows(record.artifact("details.parquet"))
    checks = 0
    for tag in ["replicates", "property-replicates"]:
        primary = tag == "replicates"
        fits = read_rows(record.artifact(tag + ".parquet"))
        print(slug, tag, len(fits), flush=True)
        keys = fits.scenario if primary else fits["property"] + "/" + fits.cell
        indices = keys.groupby(keys).indices
        for spec in specs:
            if primary != (spec.family == "primary"):
                continue
            for name in driver.scenarios((spec, 0)).split(";"):
                block = fits.iloc[indices[name]]
                assert not block.duplicated(
                    ["replicate", "estimand"] if primary else ["replicate"]
                ).any()
                assert set(block.replicate) == set(range(spec.count))
                if not primary:
                    assert (
                        block.failed_replicates.eq(0).all()
                        and block.requested_replicates.eq(spec.count).all()
                    )
            x = details[details.group == spec.key]
            for cell, v in x.groupby("cell", observed=True):
                assert set(v.rep) == set(range(spec.count))
                rows = pd.DataFrame(gates.supplement(record, v, fits, spec.count))
                compare(rows, expected[expected.cell.isin(rows.cell)].copy())
                checks += len(rows)
        del fits, keys, indices, block
        gc.collect()
    print(
        slug,
        len(specs),
        "groups",
        sum(s.count for s in specs),
        "draws",
        len(details),
        "details",
        checks,
        "supplement readings matched",
    )
    del details
    gc.collect()
