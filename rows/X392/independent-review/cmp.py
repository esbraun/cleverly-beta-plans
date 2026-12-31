import pickle,glob
from collections import defaultdict
L={w:{k:v for f in glob.glob(f"bb_{w}_*.pkl") for k,v in pickle.load(open(f,"rb")).items()} for w in("base","build","mine")}
T=defaultdict(lambda:[0]*7+[0.,set()])
for k in L["base"]:
    a,b,c=(L[w].get(k) for w in L);t=T[k[:2]]
    if None in(a,b,c):continue
    if any(isinstance(x,str) for x in(a,b,c)):
        t[0]+=1
        if not a==b==c:t[8].add(tuple(x[:100] if isinstance(x,str) else "ok" for x in(a,b,c)))
        continue
    for e in a:
        x,y,z=a[e],b[e],c[e];t[1]+=1;t[2]+=x[0]!=y[0];t[3]+=x[5]!=y[5];t[4]+=(x[1]==x[1])and y[1]!=y[1];t[5]+=(x[1]!=x[1])and y[1]==y[1]
        t[6]+=not(x[1]==y[1] or(x[1]!=x[1] and y[1]!=y[1]))
        if y[4]!=z[4]:t[8].add(("status build/mine",y[4],z[4]))
        elif y[1]==y[1]:t[7]=max(t[7],*(abs(y[i]-z[i])/z[1] for i in(1,2,3)))
print("case P | errors estimates point-moved label-moved lost gained se-moved | max|build-mine|/se | odd")
for k,t in T.items():print(*k,"|",*t[:7],"| %.1e |"%t[7],t[8] or "")
