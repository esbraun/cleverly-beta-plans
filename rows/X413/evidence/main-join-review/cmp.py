import json
a,b={},{}
for i in(0,1):
    a.update(json.load(open(f"/tmp/rv/n-main-{i}.json")));b.update(json.load(open(f"/tmp/rv/n-join-{i}.json")))
d=[k for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)]
print(len(a),len(b),len(d))
for k in d[:20]: print(k,"\n  M",str(a.get(k))[:400],"\n  J",str(b.get(k))[:400])
