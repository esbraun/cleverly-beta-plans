"""Check the paired files, summarize logs from tmp and normalize text for handoff."""
from pathlib import Path
import json
here=Path(__file__).resolve().parent
tmp=here.parents[4]/"tmp"
def write(name,lines):
    (here/name).write_text("\n".join(lines)+"\n",newline="\n")
def lines(name):
    return (here/name).read_text().splitlines()
base,ref,build=[json.loads((here/(key+'.json')).read_text()) for key in ('base','prototype','build')]
assert ref==build
assert all(v[:4]==base[k][:4] and (v[2] or v==base[k]) for k,v in build.items())
unchanged=[v for v in build.values() if v[2]==0]
print(len(build),'cases',len(unchanged),'without activation',sum(v[0] for v in unchanged),'records in these')
assert lines("base.out")==lines("tmle.out")
assert lines("base-options.out")==lines("tmle-options.out")
assert all("ok ok" in line for line in lines("tmle-options.out"))
write("options.out",["strata cluster weights missing (one bit each), ordinary fit + load + replay, bootstrap + load, SHA-256 of estimate records","BASE and build agree on all 32 pairs."]+lines("tmle-options.out"))
def status(name):
    rows=lines(name+"-status.out")
    return [rows[0]]+[row.split()[:2]+row.split()[3:] for row in rows[1:]]
assert status("base")==status("tmle")
assert len(lines("mutations.out"))==44 and all("detected" in row for row in lines("mutations.out"))
logs=[]
for key in ["init","mem","guard","guard2","static","near","compare","repair"]:
    log=(tmp/(key+".log")).read_text().splitlines()
    logs.extend([key]+[x for x in log if x.startswith(("FAILED tests/","SKIPPED ["))]+[log[-1]])
write("pytest.out",logs)
for key in ("impact","prose"):
    write(key+".out",(tmp/(key+"-final.log")).read_text().splitlines())
for p in here.iterdir():
    if p.is_file():
        if b'\r' in p.read_bytes():p.write_text(p.read_text(),newline="\n")
        assert p.stat().st_size<1_000_000 and b':\\Users' not in p.read_bytes(),p
print("paired comparisons passed, files LF and below 1 MB")
