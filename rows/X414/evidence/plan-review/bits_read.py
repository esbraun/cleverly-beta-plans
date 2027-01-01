import json,glob,collections as C
rows=[json.loads(l) for f in sorted(glob.glob("bits-[0-9].txt")) for l in open(f)]
E=[r for r in rows if r[0]=="est"]; print("fits",len({r[1] for r in rows}),"refused",sum(r[0]=="refused" for r in rows),"on support records",sum(r[0]=="refused" and r[3] for r in rows),"estimates",len(E))
print("label x any caution",C.Counter((r[3],bool(r[4])) for r in E))
print("status x any caution",*C.Counter((r[5],bool(r[4])) for r in E).items(),sep="\n ")
t=[r[r.index("tilt")+1:r.index("tilt")+5] for r in E if "tilt" in r]; print("tilt targets",len(t),"row covers",sum(x[0] for x in t),"licensed now",sum(x[1] for x in t),"with the caution rule",sum(x[2] for x in t))
o=[(r,x) for r in E if "ovb" in r for x in r[r.index("ovb")+1]]; print("bound limits",len(o),"row covers",sum(x[0] for _,x in o),"now",sum(x[1] for _,x in o),"caution rule",sum(x[2] for _,x in o),"differ",[(r[1],r[2],r[3],r[4],x) for r,x in o if x[1]!=x[2]][:20])
print("errors",C.Counter(y for r in rows for y in r if isinstance(y,str) and ("error" in y.lower())))
