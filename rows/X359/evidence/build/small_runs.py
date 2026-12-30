"""Recompute finite probe and cluster smoke rows without rewriting study data."""
from pathlib import Path
import sys
import cleverly
import pandas as pd
from tests.studies import projection_methods_limit as limit
from tests.diagnostics.x359_projection import run
tree = sys.argv[1]
file = Path(cleverly.__file__).resolve().relative_to(Path.cwd())
assert file == Path(tree + "/src/cleverly/__init__.py")
print(file.as_posix())
rows = []
for mode in limit.probe_modes():
    block = [row for i in range(2) for row in limit.probe_rows(mode,i)]
    print(mode, len(block))
    rows.extend(block)
folder=Path("tmp/x359-r6")/tree
folder.mkdir(parents=True,exist_ok=True)
def compare(frame,name):
    path = folder / name
    frame.to_parquet(path,index=False)
    if tree == "tmle":
        pd.testing.assert_frame_equal(frame.reset_index(drop=True).drop(columns=["cpu_seconds"],errors="ignore"),
                                      pd.read_parquet(folder.parent/"before"/name).drop(columns=["cpu_seconds"],errors="ignore"),check_exact=True)
        print(name,len(frame),"identical rows excluding timing")
compare(pd.DataFrame(rows),"finite.parquet")
for count in (20,30,39):
    run.refit(folder,"equal10",count,2)
    compare(pd.read_parquet(folder/f"equal10-{count}-2.parquet"),f"cluster-{count}.parquet")
