"""Recompute the three readings of affected gates without changing the fit tables."""

import warnings, hashlib
from pathlib import Path
import pandas as pd
import numpy as np
import cleverly
from tests.studies import x334_fits as f, x334_gates as g, x334_driver as driver
from tests.studies.evidence.manifest import read_rows
from tests.unit.test_x334_registration import compare

warnings.filterwarnings("ignore")
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
out = Path(__file__).parent


def rows(name):
    return {
        key: (sig, int(hit))
        for key, sig, hit in (x.split() for x in (out / (name + ".tsv")).read_text().splitlines())
    }


off, now = rows("off"), rows("now")
assert off.keys() == now.keys()
assert [key for key in now if now[key] != off[key]] == ["policy_pair/1955"]
record = f.c.STUDY
specs = list(f.cells(record.slug))
tables = [
    read_rows(record.artifact(s + ".parquet"))
    for s in ("replicates", "property-replicates", "details")
]
primary, props, details = tables
expected = pd.read_csv(record.artifact("gates.csv"))
for reading in ("off", "on", "revision"):
    q = props.copy()
    x = details.copy()
    lost = 0
    for spec in specs:
        k = spec.label
        ids = [
            int(key.split("/")[1])
            for key in now
            if key.startswith(k + "/")
            and off[key][0] != "lost"
            and (reading == "on" or reading == "revision" and now[key][0] == "lost")
        ]
        if not ids:
            continue
        mask = q.cell.eq(k) & q.replicate.isin(ids)
        detail = x.cell.eq(k) & x.rep.isin(ids)
        assert mask.sum() == detail.sum() == len(ids)
        lost += len(ids)
        q.loc[mask, "withheld"] = 1
        q.loc[mask, "covered"] = 0
        x.loc[detail, "shown"] = False
        x.loc[detail, "flag"] = False
        x.loc[detail, "reported"] = np.nan
    gates = g.replay(record, specs, driver.scenarios, primary, q, x)
    if reading == "off":
        compare(gates, expected)
    failed = gates.loc[gates.passed.eq(False), "cell"].tolist()
    print(reading, len(gates), "additional losses", lost, "failed", failed)
    if reading != "on":
        assert not failed
    if reading == "revision":
        for a in gates[gates.cell.str.startswith("policy_pair")].itertuples():
            print(a.cell, a.value, a.passed, a.lost, a.lower, a.upper)
print("MTP")
other = (out.parent / "overlap/other.out").read_text().splitlines()
n = 0
for spec in f.cells(f.m.STUDY.slug):
    cfg = (
        f.m.TWINS[spec.label][0]
        if spec.family == "primary"
        else f.mp.config_of(spec.family, spec.label)
    )
    assert cfg.kind in {"pricing", "pricing_property", "pricing_learned", "boundaries"}
    h = hashlib.sha256()
    for j in range(spec.count):
        h.update(f"{spec.seed(j)}\n".encode())
    assert any(s.startswith(spec.key + " ") and s.endswith(h.hexdigest()) for s in other)
    n += spec.count
print(n, "continuous-dose seeds matched")
spec = next(s for s in f.cells(f.h.STUDY.slug) if s.key == "root_n_and_efficiency-n_1000")
try:
    f.fit_one((spec, 772), spec.seed(772))
except f.h.HeldCellError as exc:
    print("whole fit loss", exc)
else:
    raise AssertionError("whole-fit refusal missing")
assert g.pf.allowed(0.01, spec.count) >= 1
print("allowed losses", g.pf.allowed(0.01, spec.count))
q = read_rows(f.h.STUDY.artifact("property-replicates.parquet"))
q = q.loc[q["property"] == "root_n_and_efficiency"]
from tests.studies import x334_nested as nested, x334_design as design

for label in f.h.LADDER_LABELS:
    for stat, suffix in [("spread", "empirical_sd"), ("reported", "reported_se")]:
        samples = []
        for size in f.hp.RATE_SIZES:
            d = q.loc[q.cell == f"{label}__n_{size}"].sort_values("replicate")
            v = d.estimate - d.truth if stat == "spread" else d.std_error
            sample = v.to_numpy().copy()[None, :]
            if size == 1000:
                sample[0, 772] = np.nan
            samples.append(sample)
        seed = design.stream_seed(f.h.STUDY, "root_n_rate", label, suffix)
        limits = nested.slope(
            f.hp.RATE_SIZES, samples, np.random.SeedSequence(seed).spawn(len(samples)), stat
        )
        print(label, stat, limits.ravel(), design.within(limits, -0.625, -0.375))
print("done")
