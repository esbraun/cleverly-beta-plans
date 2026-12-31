from collections import Counter,defaultdict
from pathlib import Path
import json,math
p=Path(__file__).with_name("smoke.txt")
times=Counter()
a=defaultdict(Counter)
for line in p.read_text().splitlines():
    d=json.loads(line)
    assert not d["errors"]
    name=d["key"][0]
    times[name]+=d["cpu"]
    for k,c in d["counts"].items():
        if len(d["key"])==1:key=k
        elif k.endswith("__t_reference"):
            key=name+(" up" if d["key"][2]>=(9 if name=="tmle_in_sample_known" else 10) else " below")
        else:continue
        a[key].update(c)
print("CPU",times,sum(times.values())/3600)
for k,c in a.items():
    print(k,*(f"{s}={c[s]}" for s in ["n","moved","replaced","hit","flips","lost","gain","attempt"]), "rms multiplier", math.sqrt(c["bsq"]/c["asq"]))
c=a["packed_ratio__V__corrected"]
f=math.sqrt(c["bsq"]/c["asq"])
print("projected RMS estimate and ends",[x*f for x in (1.0353137581,1.0169610688,1.0577517361)])
print("projected coverage",.961216667+c["hit"]/c["n"])
r=a["packed_ratio__V__first_order"]
print("projected control",.8855+r["hit"]/r["n"])
u,v=[a["packed_ratio__one__"+x] for x in ("corrected","first_order")]
print("projected width",1.0000954578648042+u["bwidth"]/v["bwidth"]-u["awidth"]/v["awidth"])
