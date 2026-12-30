"""Check for repeated integer sample seeds including the unsampled LTMLE suffix."""

from pilot import out, np, pd
from tests.studies.x334_fits import cells, RECORDS
from tests.studies.mtp_boundary_pilot import pilot_seed

seeds = {}


def check(value, name):
    if value in seeds:
        raise ValueError((value, name, seeds[value]))
    seeds[value] = name


pilots = list(pd.read_csv(out / "pilots.csv").cell.unique()) + ["boundaries_ltmle_p4"]
from tests.studies.x334_fits import h

for spec in cells(h.STUDY.slug):
    if spec.family in ("double_robustness", "root_n_and_efficiency"):
        for i in range(200):
            check(pilot_seed(spec.key, i), (spec.key, i))
for k in pilots:
    for i in range(1000):
        check(pilot_seed(k, i), (k, i))
print("pilots", len(seeds))
for slug in RECORDS:
    for spec in cells(slug):
        for i in range(spec.count):
            check(spec.seed(i), (slug, spec.key, i))
print("combined", len(seeds))
