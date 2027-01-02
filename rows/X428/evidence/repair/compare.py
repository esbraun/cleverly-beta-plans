from pathlib import Path
root=Path(__file__).parent
def read(name):
    return [line.split() for line in (root/name).read_text().splitlines()]
rows=list(zip(read("before.txt"),read("after.txt"),strict=True))
for group in ("independent","grouped"):
    errors=[]
    for a,b in rows:
        if (a[0]=="independent")!=(group=="independent"):continue
        assert a[:-1]==b[:-1]
        ref,own,value=map(float,b[3:])
        assert abs(ref-own)<1e-12
        assert value>=float(a[-1])-1e-12
        errors.append(abs(value-(float(a[-1]) if group=="independent" else ref)))
    assert max(errors)<1e-12
    print(group,len(errors),max(errors))
