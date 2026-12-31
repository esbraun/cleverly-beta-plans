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
from tests.studies.evidence import manifest
from tests.diagnostics import rm18_shared
import os,json,types
for k in rm18_shared.THREAD_VARIABLES:os.environ[k]="1"
previous=f.ratio_baseline()["manifest"]["generated_with"]["subject"]
revision=previous["cleverly_commit"]
run=dst.resolve()/revision
for key in keys:
    label=f.key_label(key)
    here=run/"keys"/label
    here.mkdir(parents=True)
    (here/"source.json").write_text(json.dumps(dict(subject=previous,modules=manifest.study_module_hashes(f.STUDY),baseline=f._INHERITED,reason=f._REASON,command=["synthetic"])))
    for name,frame in fresh.items():
        if "option" in frame:
            block=frame.loc[(frame.law==key[0])&(frame.clusters==key[2])]
        else:
            col=next(c for c in ("cell","estimate_cell","scenarios") if c in frame)
            block=frame.loc[frame[col].str.contains(f"__{key[0]}__j{key[2]}(?:__|$)")]
        if name=="property-failures.csv" and block.empty:continue
        if name.endswith(".csv"):block.to_csv(here/name,index=False)
        else:block.to_parquet(here/name,index=False)
    (here/"done").touch()
with patch.object(manifest,"_git",return_value=revision),patch.object(manifest,"provenance",return_value=previous):
    f._replace_ratio(types.SimpleNamespace(output=dst,revision=revision,replace_ratio="combine",rank=None))
dst=run/"record"
assert f._table(dst/f.POINT_FLOORS).equals(f._table(f.STUDY.artifacts/f.POINT_FLOORS))
print("dry combine only, synthetic source. all inherited rows and floors match")
