from statistics import median
from pathlib import Path
runs={"mainbench":[],"tmle":[]}
first=None
for line in Path("benchmarks.log").read_text().splitlines():
    if line in runs:
        tree=line
        points={}
    elif line.startswith("seconds "):
        seconds=float(line.split()[1])
        cpu=float(line.split()[4])
        mib=float(line.split()[-1])
        runs[tree].append((seconds,cpu,mib))
        if first is None:first=points
        assert first==points
    elif line.startswith("100000 "):
        assert line.split()[:3]==['100000','82393','9']
    else:
        key,psi,added=line.split()
        points[key]=psi
for name,sample in runs.items():
    assert len(sample)==3
    s,c,m=zip(*sample)
    print(name,"wall",s,"CPU",c,"RSS",m)
    print("median seconds",median(s),"median CPU",median(c),"peak MiB",max(m))
print("point estimates identical",len(first))
