"""Compare every historical floor, red verdict and owner to a separate BASE run."""
import json
from tests.studies.evidence import red_cells as c
from tests.studies import few_cluster_point_estimands as p
import csv
from pathlib import Path
point={(f,k):c.package_floor(f,k) for f,k in p.recorded_floors()}
panel={}
for study in ('designs','msm'):
    table=Path("tests/canonical")/("few_cluster_longitudinal_"+study)/"point-floors.csv"
    for r in csv.DictReader(table.open()):
        key=(r["package_family"],r["kind"],r["design"])
        assert key not in panel
        panel[key]=c.package_floor(*key)
print("point",len(point),"panel",len(panel))
for key,v in sorted((point|panel).items()):print(json.dumps([key,v]))
for record in c.registered():
    for row in c.red_rows(record,c.frames(record)):
        print(row,c.OWNERS.get(row.key))
