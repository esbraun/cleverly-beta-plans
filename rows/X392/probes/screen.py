"""Stopped-row inventory. Run from the directory containing tmle and plans."""
from pathlib import Path
from collections import Counter
import re,subprocess,time
from tests.studies.evidence.registry import registered
from tests.studies import score_assessment as sa
import pyarrow.parquet as pq
root=Path("tmle").resolve()
skipped={s[2:] for s in subprocess.check_output(["git","-C","tmle","ls-files","-t","tests/canonical"],text=True).splitlines() if s.startswith("S ")}
rx=re.compile(r"\b(?:_assess_score_with_fit|assess_score|score_assessment|ConditionalContrast|EffectModification)\(")
hits={p.stem.removesuffix("_law") for p in (root/"tests/studies").rglob("*.py") if rx.search(p.read_text(encoding="utf-8"))}
print(len(registered()),sorted(hits))
start=time.process_time()
for item in registered():
    key=item.artifacts.name
    if key not in hits: continue
    prefix=item.artifacts.resolve().relative_to(root).as_posix()+"/"
    missing=[p for p in skipped if p.startswith(prefix)]
    if missing:
        print(key,"sparse",len(missing))
        continue
    for path in item.artifacts.glob("*replicates*.parquet"):
        col="cell" if path.name.startswith("property") else "scenario"
        counts=Counter()
        for batch in pq.ParquetFile(path).iter_batches(8192,columns=[col],use_threads=False):
            counts.update(batch.column(0).to_pylist())
        print(key,col,len(counts),sum(counts.values()))
        if key=="score_assessment":
            by=Counter()
            for label,n in counts.items():
                groups=[g for g in sa.GROUPS if (label==g.label or any(label in cells for cells in sa.group_cells(g).values()))]
                by[tuple(sorted(set((g.scale,g.law=="trial") for g in groups)))]+=n
            print(by,[k for k in counts if not any(k==g.label or any(k in cells for cells in sa.group_cells(g).values()) for g in sa.GROUPS)][:4])
print("scan CPU",time.process_time()-start)
