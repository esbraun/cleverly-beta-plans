"""Trace registered module dependencies and count physical rows in batches."""
from pathlib import Path
import json,re,subprocess,time,collections
import pyarrow.parquet as pq
from tests.studies.evidence.registry import registered
root=Path("tmle").resolve()
pattern=re.compile(r'\b(?:_assess_score_with_fit|assess_score|score_assessment|ConditionalContrast|EffectModification|effect_modification_coefficients)\s*\(|\blog_crr_projection\b')
matches={p.relative_to(root).as_posix() for p in (root/"tests/studies").rglob("*.py") if pattern.search(p.read_text(encoding="utf8"))}
skip={l[2:] for l in subprocess.check_output(["git","-C","tmle","ls-files","-t","tests/canonical"],text=True).splitlines() if l.startswith("S ")}
def records():
    for s in registered():
        path=s.artifacts
        modules=set(json.loads((path/"manifest.json").read_text())["study_module_sha256"])
        key=path.name
        modules.update(x.replace(".","/")+".py" for x in (s.runner_module,s.properties_module))
        hits=matches&modules
        if hits:yield s,hits
if __name__=="__main__":
    start=time.process_time()
    print("registered",len(registered()),"matching sources",sorted(matches))
    for s,hits in records():
        path=s.artifacts
        missing=[l for l in skip if l.startswith(path.relative_to(root).as_posix()+"/")]
        print(path.name,sorted(Path(h).stem for h in hits),"absent",len(missing))
        for f in sorted(path.glob("*.parquet")):
            pf=pq.ParquetFile(f)
            print(" ",f.name,pf.metadata.num_rows,",".join(pf.schema.names)[:210] if not "part-00" in f.name or "001" in f.name else "")
    print("cpu",time.process_time()-start)
