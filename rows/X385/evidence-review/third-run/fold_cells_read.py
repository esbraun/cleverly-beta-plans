"""Gates of the finished streams with the estimates that the built package withholds. Use: fold_cells_read.py CELLS.json EXTENDED.sqlite, on BASE."""
import json,sqlite3,sys,warnings;warnings.filterwarnings("ignore")
from importlib import import_module
import streams
from sampled import Study
w=json.load(open(sys.argv[1])); slug="learned-rule-fold-covariance"
n={c.split("__")[0]:k for c,k in sqlite3.connect(sys.argv[2]).execute("select cell,count(*) from flags group by 1")}
st=Study(*(import_module("tests.studies."+m) for m in streams.modules[slug]))
for r in streams.gates():
    s=r["cell"].split("__")[0]
    if r["study"]!=slug or r["gate"]!="property" or n.get(s,0)+400<int(r["draws"]): continue
    d=w["calls" if r["family"]=="contrast_calls" else "readings"]
    print(r["family"],r["cell"],r["role"],r["draws"],"hidden",len(d["__".join(r["cell"].split("__")[:2])]["new"]),"(before, as misses, left out)",
      st.read(r,{q:set(d["__".join(q[1].split("__")[:2])]["new"]) for q in st.dependencies(r)},True),flush=True)
