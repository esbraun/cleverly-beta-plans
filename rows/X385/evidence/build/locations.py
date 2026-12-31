"""Run at checkout parent. Map build functions to BASE using their enclosing class."""
import ast
from pathlib import Path
paths = ["src/cleverly/"+name+".py" for name in (
    "longitudinal/sequential","longitudinal/baselines","longitudinal/estimator",
    "interventions/policy","estimators/tmle","estimators/iptw","_model_scope",
    "_inference_status","inference/node_variance")]
paths+=["tests/studies/"+name+".py" for name in ("sdr_repeated_properties","canonical_longitudinal_sdr","few_cluster_longitudinal_looks")]
def index(path):
    src=path.read_text(encoding="utf8")
    table={}
    def add(tree,prefix=''):
        for n in tree.body:
            if isinstance(n,(ast.ClassDef,ast.FunctionDef)):
                if isinstance(n,ast.ClassDef):
                    add(n,prefix+n.name+".")
                table[prefix+n.name]=(n.lineno,"\n".join(lines[n.lineno-1:n.end_lineno]))
    lines=src.splitlines()
    add(ast.parse(src))
    return table
for p in paths:
    print(p)
    old=index(Path("base")/p)
    new=index(Path("tmle")/p)
    for key,(n,body) in new.items():
        before=old.get(key,("-",None))
        if body!=before[1] and ('.' in key or not key[0].isupper() or key in ['_Reported','RegimenFit']) or key in ['_estimates','_policy_estimates','_natural','policy_moves_dose','joint_policy_moves','constant_last_outcome','_model_floor','estimand_interval_floor','constant_target','constant_nodes','cells_read']:
            print(key,before[0],"->",n)
