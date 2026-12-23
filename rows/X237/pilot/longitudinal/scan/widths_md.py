import json,re,sys
exec(open('/tmp/ladder.py').read().replace('print(s.slug,w,"min n",ns and ns[:3],"worst at min n ~",est)','OUT.append((s.slug,w,scan_full.get(s.slug),ns and ns[0],est))').replace('print(s.slug,w,"no properties")','OUT.append((s.slug,w,scan_full.get(s.slug),None,None))').replace('for s in registered():','OUT=[];scan_full={json.loads(l)["slug"]:json.loads(l) for l in open("/tmp/scan.jsonl")}\nfor s in registered():',1))
print("""# Widest regression of each registered in-sample longitudinal study

One replicate of each study's primary at cleverly-tmle `40bdbdc3`, 2026-12-23. A regression counts when a longitudinal nuisance routine
fits it on one fold. The ratio is columns per effective row it was fitted on (Kish size of the weights). The last column scales the ratio to the smallest
`n` among the study's calibration cells, as `ratio * n / n_min`. Learners that build their own columns inside (`CellMeans`) count the columns handed to them, and a
constant learner (`DummyClassifier`) counts none. Rows and persons are not told apart here, so a pooled fit reads visits.

| study | primary n | routine and learner | columns / rows | ratio | at smallest n |
| --- | --- | --- | --- | --- | --- |""")
for slug,w,full,nmin,est in OUT:
    if not full: print(f"| `{slug}` | | not scanned | | | |"); continue
    v={k:x for k,x in full["worst"].items() if "Dummy" not in k}
    if not v: print(f"| `{slug}` | {full['n']} | no counted regression {full['err'][:60]} | | | |"); continue
    k,x=max(v.items(),key=lambda t:t[1][0]); fn,l,_=k.split("/")
    e=round(x[0]*full["n"]/nmin,4) if nmin else None
    print(f"| `{slug}` | {full['n']} | `{fn}`, `{l}` | {x[1]} / {x[2]} | {x[0]} | {'' if e is None else f'{e} (n={nmin:g})'} |")
