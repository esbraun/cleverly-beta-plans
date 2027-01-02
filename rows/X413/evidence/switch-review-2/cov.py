# every shown estimate's caution codes must show in the summary text; and distinct lines
import json,re,collections
R=[json.loads(l) for i in range(4) for l in open(f"/tmp/rv/d{i}.jsonl")]
sig={"same_rows":r"same rows|wide|columns|same data|overfit","few_rows":r"effective rows|uneven|variance itself|fold bias|rows distinguish","few_events":r"events?|no variation|only the value|same outcome|every ","poor_overlap":r"unlikely to|expected to","limits_bind":r"limits?","few_clusters":r"clusters|degrees of freedom|PSU","not_solved":r"did not|finish|settle|solve","fixed_weights":r"weights","heavy_tail":r"carr|extreme|uncertainty","experimental":r"theory|proof|shown|proven|interval"}
miss=collections.Counter();ex={}
for r in R:
    s=r.get("summary"); 
    if not isinstance(s,str): continue
    t=re.sub(r"\s+"," ",s.split("Notes:")[-1])
    codes={c[0] for e in r["est"].values() if e["shown"] for c in e["c"]}
    for c in codes:
        if not re.search(sig.get(c,c),t): miss[c]+=1; ex.setdefault(c,[]).append(r["kind"])
    if codes and "†" not in s: miss["nomark"]+=1; ex.setdefault("nomark",[]).append(r["kind"])
print(miss); print({k:v[:6] for k,v in ex.items()})
u=collections.OrderedDict()
for r in R:
    s=r.get("summary")
    if not isinstance(s,str): print("NOSUM",r["kind"],r.get("refused","")[:60] or str(s)[:100]); continue
    n=s.split("Notes:")[-1]
    for b in re.split(r"\n(?=\[\d+\] )",n):
        if "Read the caution" in b or "Assumptions:" in b or "cautions above" in b: u.setdefault(re.sub(r"\[\d+\] ","",b,1),[]).append(r["kind"])
import random
txt="\n".join(f"## {len(v)} {v[0]}\n{k}" for k,v in u.items()); open("/tmp/rv/blocks.txt","w").write(txt); print(len(u),len(txt))
