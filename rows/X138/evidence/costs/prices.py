"""Run from the parent of both checkouts. Compare emitted and frozen prices."""
import ast
import hashlib
import json
from pathlib import Path

probes = Path(__file__).resolve().parents[2] / "probes"
raw = (probes / "p03c-frozen.json").read_bytes()
data = json.loads(raw)
digest = data.pop("sha256")
body = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
assert hashlib.sha256(body).hexdigest() == digest == "13eb712f8ca084bdb047545756a0bacb88c537aa9e439090cce6c463ac754a81"
print("canonical", digest, "file", hashlib.sha256(raw).hexdigest())
table = (probes / "p03c-fit.txt").read_text().split("COSTS: ")[1].split(" = ", 1)[1].split("\n\n")[0]
tree = ast.parse(table, mode="eval").body
accepted = {}
for key, value in zip(tree.keys, tree.values):
    pair = ast.literal_eval(key)
    literal = ast.get_source_segment(table, value)
    assert literal == data["costs"]["|".join(pair)]
    member, task = pair
    if member == "hist_gradient_boosting":
        for kw in value.keywords[1:]:
            assert [k.value for k in kw.value.keys] == [2, 4]
            kw.value.keys.pop()
            kw.value.values.pop()
    elif pair == ("lasso", "classification"):
        value.keywords = value.keywords[:1]
    else:
        continue
    accepted[pair] = value
print("All six emitted literals match frozen text.")
source = Path("tmle/src/cleverly/learners/_cost.py").read_text()
shipped = next(n.value for n in ast.parse(source).body if isinstance(n, ast.AnnAssign) and n.target.id == "COSTS")
if shipped.keys:
    assert {ast.literal_eval(k): ast.dump(v) for k,v in zip(shipped.keys, shipped.values)} == {k:ast.dump(v) for k,v in accepted.items()}
    print("Shipped literals match after exclusions.")
for pair, model in accepted.items():
    fields = {kw.arg: kw.value for kw in model.keywords}
    for n, shape in [(1000,(4,5,6,7)),(20000,(1,2,3,24))]:
        x = {kw.arg: ast.literal_eval(kw.value) for kw in fields["cpu"].keywords}
        s = x["f0"] + x["f1"]*n
        if "c" in x:
            print(pair,n,s+x["c"]*n*sum(shape))
            continue
        s += sum(w*(a+b*n) for w,a,b in zip(shape,x["a"],x["b"]))
        times = []
        for name in ("cpu_delta","wall_delta"):
            d = {kw.arg: ast.literal_eval(kw.value) for kw in fields[name].values[0].keywords}
            times.append(s+d["g0"]+sum(w*(u+t*n) for w,u,t in zip(shape,d["u"],d["t"])))
        print(pair,n,s,*times)
