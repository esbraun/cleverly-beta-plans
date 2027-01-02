"""Compare all numeric entries and check the printed blocks against the fitted records."""
import json,re
from pathlib import Path
def data(tag,folder):
 d={}
 for i in range(2):
  d.update(json.loads(Path(f"{folder}/out/n-{tag}-{i}.json").read_text()))
 return d
def runs(folder):
 return {r["kind"]:r for f in Path(folder,"out").glob("d*.jsonl") for r in map(json.loads,f.read_text().splitlines())}
a,b=runs("before"),runs("after")
assert set(a)==set(b)
print(len(a),"fits attempted",sum('refused' in r for r in b.values()),"refused")
for k,r in b.items():
 assert a[k].get('refused')==r.get('refused'),k
 assert not str(r.get('summary')).startswith('ERR'),k
 if a[k].get("warn")!=r.get("warn"):
  print("warning wording:",k)
  assert k=="categorical_mtp" and str(a[k]["warn"]).replace("its support label names","studied")==str(r["warn"])
print("All refusals equal; warnings equal except the reviewed wording above")
for k,r in b.items():
 if "summary" not in r:continue
 s=r["summary"].split("Notes:")[-1]
 blocks=[p for p in re.split(r"\n(?=\[\d+\] )",s) if "Read the caution" in p or "Assumptions:" in p or "cautions above" in p]
 assert sum(len(p.splitlines()) for p in blocks)<=25,k
 assert not re.search(r"w / |prod g| @ t=[^.]{0,20}visit|(ate|rr|or|att) arm|ey_regimen\[[^\]]*\], visit"," ".join(" ".join(blocks).split())),k
print("All blocks within 25 lines, no internal names matching review patterns")
x,y=data("base","before"),data("tmle","after")
diff=[k for k in x.keys() | y.keys() if x.get(k)!=y.get(k)]
print(len(x),len(y),"entries;",len(diff),"differences",sorted(diff)[:10])
assert not diff and len(x)==813
