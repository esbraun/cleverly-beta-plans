import glob,json
g=lambda t:{r['kind']:r for f in glob.glob(t+"_?.jsonl") for r in map(json.loads,open(f))}
a,b=g("base"),g("fix"); d=[k for k in a if a[k]!=b.get(k)]
print(len(a),len(b),"estimates",sum(len(r)-2 for r in a.values()),"differ:",d, "errors",sum('error' in r for r in b.values()))
for k in d[:8]:
    print(k,[(x,a[k].get(x),b.get(k,{}).get(x)) for x in a[k] if a[k].get(x)!=b.get(k,{}).get(x)][:2])
