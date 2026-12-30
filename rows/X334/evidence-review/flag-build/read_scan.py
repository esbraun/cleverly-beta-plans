import json,collections
R=[json.loads(l) for l in open('/tmp/scan.jsonl')]
print(collections.Counter(r[2].split(' rep')[0][:40] for r in R).most_common(40))
g=collections.defaultdict(list)
for row,cell,st,out in R:
    for n,lab,fam,b,cl,rec,sc,t,tr in out:
        if fam=='binomial' and lab=='supported' and (rec is None or not all(rec)): g[(row,st.split()[1:3].__str__(),cl,sc,str(rec),t)].append(n)
for k,v in sorted(g.items()): print(k,v[:7])
