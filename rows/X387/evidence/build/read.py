"""Check every common field, retaining only differences in the log."""
import sys,json
def load(path):
    return dict(map(json.loads,open(path)))
a,b=map(load,sys.argv[1:])
assert len(a)==32 and a.keys()==b.keys()
total=0
for name,fields in a.items():
    right=b[name]
    assert right.keys()==fields.keys()
    changed={}
    for k,x in fields.items():
        y=right[k]
        total+=1
        if x==y:continue
        if k=='warnings':
            changed[k]=[len(x),len(y),[w[1][:55] for w in y if w not in x]]
        else:
            changed[k]=[j for j,z in enumerate(zip(x,y,strict=True)) if z[0]!=z[1]]
    if changed:print(name,changed)
print(len(a),'reports',total,'records')
for name,fields in a.items():
    right=b[name]
    restored=[k for k,x in fields.items() if k.startswith("ey_") and x[2]!=right[k][2]]
    for k,x in fields.items():
        y=right[k]
        if k in restored:
            assert x[:2]==y[:2] and x[3:6]==y[3:6] and y[7]>0,(name,k)
        elif k=='warnings' and restored:
            assert sum('widened interval' in message for _,message in y)==1
        else:assert x==y,(name,k)
print('PASS')
