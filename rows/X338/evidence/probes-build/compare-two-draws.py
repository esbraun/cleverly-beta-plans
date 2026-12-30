import json
def load(p):
    for l in open(p):
        if l.startswith("C4 {"): return json.loads(l[3:])
a=load("/home/user/x338-cmp.txt"); b=load("/home/user/x338-plans/rows/X338/evidence/build/probes.txt")
def diff(x,y,path=""):
    if isinstance(x,dict):
        for k in set(x)|set(y or {}): yield from diff(x.get(k),(y or {}).get(k),path+"."+k)
    elif x!=y: yield path,x,y
d=list(diff(a,b))
print("differences:",len(d))
for t in d[:40]: print(t)
