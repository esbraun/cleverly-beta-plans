import json,warnings;warnings.filterwarnings("ignore")
from importlib import import_module
import streams
from sampled import Study
w=json.load(open("/tmp/w/rep/strata_cells.json"))
st=Study(*(import_module("tests.studies."+m) for m in streams.modules["learned-rule-strata"]))
for r in streams.gates():
    if r["study"]=="learned-rule-strata" and r["cell"] in w and r["gate"]!="report":
        q=st.dependencies(r); print(r["cell"],r["role"],len(w[r["cell"]]),st.read(r,{x:set(w.get(x[1],[])) for x in q},True))
