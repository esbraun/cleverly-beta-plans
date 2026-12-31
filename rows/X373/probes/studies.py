"""From workspace root. Inventory exposure. Select all cells by table and record number."""
import time
start=time.process_time()
import csv,json,subprocess
from pathlib import Path
from collections import Counter
from tests.studies.evidence.registry import registered

root=Path("tmle").resolve()
here=Path(__file__).resolve().parent
tracked=set(subprocess.check_output(["git","-C","tmle","ls-files","tests","src"],text=True).splitlines())
terms=("torch","tdtransformer","deep_ltmle","threads_per_fit","set_thread_limit","refresh_thread_pools","get_num_threads")
hits=Counter()
totals=Counter()
memo={}
def available(p):
    return p.relative_to(root).as_posix() in tracked and p.is_file()
def scan(s):
    s=s.lower()
    return [term for term in terms if term in s]

with (here/"inventory.tsv").open("w",encoding="utf8",newline="") as out:
    w=csv.writer(out,delimiter="\t",lineterminator="\n")
    w.writerow(["study","directory","summary","properties","equivalence","performance-tests","screen"])
    for r in registered():
        d=r.artifacts.resolve()
        manifest=d/"manifest.json"
        assert available(manifest)
        m=json.loads(manifest.read_text(encoding="utf8"))
        refs=m["study_module_sha256"]
        matches=set()
        try:
            r.runner()
            r.properties()
        except Exception as exc:
            matches.add(type(exc).__name__)
        for path in refs:
            if not path.endswith(".py"): continue
            if path not in memo:
                p=root/path
                memo[path]=["missing"] if not available(p) else scan(p.read_text(encoding="utf8")) if path.startswith("tests/") else []
            if memo[path]:
                matches.update(memo[path])
                print(r.slug,path,memo[path])
        counts=[]
        for name in ["summary","properties","equivalence","performance-tests"]:
            p=d/(name+".csv")
            n=0
            if available(p):
                with p.open(encoding="utf-8-sig",newline="") as f:
                    reader=csv.reader(f)
                    header=next(reader)
                    for n,row in enumerate(reader,1):
                        matches.update(scan(" ".join(row)))
            elif p.relative_to(root).as_posix() in tracked: matches.add("absent-"+name)
            totals[name]+=n
            counts.append(n)
        matches.update(scan(str(m.get("configuration",{}))))
        if not counts[0]: matches.add("no_summary")
        flag="+".join(sorted(matches)) or "clear"
        hits[flag]+=1
        if flag!="clear": print(r.slug,flag)
        w.writerow([r.slug,d.relative_to(root).as_posix(),*counts,flag])
print(hits,totals,"cpu s",time.process_time()-start)
