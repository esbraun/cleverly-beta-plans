"""Time all designs on development draws. Compare historical controls across trees."""
from pathlib import Path
import sys,time,json,importlib.util,warnings
import cleverly,psutil
import numpy as np

warnings.filterwarnings("ignore")
tree=Path(cleverly.__file__).resolve().parents[2].name
assert tree in ("base","tmle")
print("import",tree)
spec=importlib.util.spec_from_file_location("design","tmle/tests/studies/policy_difference_interval.py")
d=importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
out={}
for j in range(4):
    for law in range(3):
        tick=time.process_time()
        for i in range(2):
            # Use the exact pre-X352 median on BASE for the historical control.
            if tree=="base":
                from cleverly.inference import influence as inf
                inf.ParameterEstimate._split_variance=property(lambda self:self.variance)
            row=d.attempt(i,j,law,smoke=True)
            if row["error"]:
                fit=d.fresh(np.random.default_rng([39638972,i,j,law]),j,law)
                print(row["error"],list(fit.estimates))
                list(d.read(fit,j,law))
                raise ValueError("smoke")
            for r in row["rows"]:
                assert r["shown"]
                k=str((j,law,i,r["key"],r["stage"]))
                out[k]=[r["point"],r["status"],r["support"],r["built" if tree=="base" else "main"]]
        print(j,law,round((time.process_time()-tick)/2,4),round(psutil.Process().memory_info().peak_wset/2**20),flush=True)
p=Path(__file__).with_name("controls.txt")
if tree=="base":
    p.write_text(json.dumps(out,indent=1)+"\n",encoding="utf8",newline="\n")
else:
    baseline=json.loads(p.read_text())
    print("different", [k for k in out if baseline[k]!=out[k]][:3])
    assert baseline==out
    print(len(out),"matching controls")
for rate in [.925,.9]:
    for n in (1000,3000):
        print(rate,n,min(i for i in range(n+1) if d.coverage(i,n,lower=rate)["result"]=="clear"),
              max(i for i in range(n+1) if d.coverage(i,n,upper=rate)["result"]=="clear"))
