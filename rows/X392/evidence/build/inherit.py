"""Dry combine using existing records as stand-ins. No draws or registration."""
import cleverly
from pathlib import Path
assert Path(cleverly.__file__).is_relative_to(Path.cwd())
from tests.studies import few_cluster_point_estimands as f
import pandas as pd
from unittest.mock import patch
import sys
dst=Path("../scratch")/sys.argv[1]
dst.mkdir()
print(f.ratio_baseline()["manifest_sha256"])
keys=sum(f.ratio_shards(),[])
fresh={}
for name in ("properties.csv","property-failure-accounting.csv","property-failures.csv","property-replacements.csv","property-moments.parquet","property-audit-rows.parquet","property-timing.csv"):
    frame=f._table(f.STUDY.artifacts/name)
    sub=frame.loc[f._ratio_rows(frame)].copy()
    print(name,len(frame),len(sub),flush=True)
    fresh["key.csv" if name=="property-timing.csv" else name]=sub
with patch.object(f,"_collect_keys",return_value=fresh):
    f._combine_ratio(dst,dst)
assert f._table(dst/f.POINT_FLOORS).equals(f._table(f.STUDY.artifacts/f.POINT_FLOORS))
print("all inherited rows and floors match")
