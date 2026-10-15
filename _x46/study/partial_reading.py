import sys
sys.path.insert(0, "/home/claude/cleverly-tmle")
from pathlib import Path
import pandas as pd
from tests.diagnostics.x46_sizing import run
work = Path("/home/claude/cleverly-beta-plans/_x46/study/sizing")
laws = [n for n, s in run.SETS.items() if s[1] == "law"]
frames = pd.concat([run._collect(work, n) for n in laws], ignore_index=True)
rows = frames.loc[frames["kind"] == "estimate"].drop(columns=["kind", "band_covered", "pointwise_covered", "critical"])
bands = frames.loc[frames["kind"] == "band", ["set", "scenario", "replicate", "name", "band_covered", "pointwise_covered", "critical", "cpu"]]
stab = pd.concat([run._collect(work, n) for n, s in run.SETS.items() if s[1] == "stability"], ignore_index=True)
out = run.reading(rows, bands, stab)
out.to_csv("/home/claude/cleverly-beta-plans/_x46/study/partial/reading.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 20, "display.max_rows", 300)
print(out.round(4).to_string())
print(rows.groupby(["set","scenario"])["cpu"].agg(["mean","count"]))
