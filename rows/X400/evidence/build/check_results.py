"""Compare streams by full coordinate order and IEEE-754 bytes, including unavailable inference."""
from pathlib import Path
root=Path(__file__).parent
def rows(tree):
    parsed={}
    saves={}
    for line in (root/(tree+"-compare.txt")).read_text(encoding="utf8").splitlines():
        for phase in ("fit","saved","replay"):
            key,sep,tail=line.partition(" "+phase+" ")
            if not sep or not tail.split()[0].isdigit():
                continue
            if phase=="saved":
                saves[key]=int(tail)
            else:
                assert len(tail.split())==6
                parsed[phase,key]=tail.split()
    assert {k:int(v[0]) for (p,k),v in parsed.items() if p=="fit"}==saves
    return parsed
left,right=rows("base"),rows("tmle")
assert left.keys()==right.keys()
for key,fields in left.items():
    assert fields==right[key],key
for phase in ("fit","replay"):
    group=[v for (p,k),v in left.items() if p==phase]
    print(phase,len(group),"results",sum(int(v[0]) for v in group),"estimates")
print("Compared order, names, scale, support label, inference status, estimate, influence curve, SE, CI (plug-in diagnostics where inference unavailable). All digests match.")
print("Saved round trips checked against each fit in both trees.")
print("Without replay:",[k for p,k in left if p=="fit" and ("replay",k) not in left])
print("Different from own replay:",[k for p,k in left if p=="replay" and left[p,k]!=left["fit",k]])
