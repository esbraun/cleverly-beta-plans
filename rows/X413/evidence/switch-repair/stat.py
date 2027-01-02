import json,re,collections
R=[json.loads(l) for i in range(4) for l in open(f"out/d{i}.jsonl")]
w=0;wk=[];L=[];dup=[];inner=[]
for r in R:
    s=r.get("summary")
    if not isinstance(s,str): continue
    for q,e in r["est"].items():
        if not e["shown"] and e["c"]: w+=1; wk.append(r["kind"])
    n=s.split("Notes:")[-1]
    blocks=[b for b in re.split(r"\n(?=\[\d+\] )",n) if "Read the caution" in b or "Assumptions:" in b]
    ln=sum(b.count("\n")+1 for b in blocks); L.append((ln,r["kind"]))
    t=re.sub(r"\s+"," "," ".join(blocks))
    bodies=re.findall(r"(the smaller arm has about \d+ effective rows|models were fitted and evaluated on the same rows|only about [\d,]+ of them are expected to get it|has \d+ (?:non-)?events?)",t)
    if "band:" in t or "bootstrap:" in t or "adjusted p-values:" in t: dup.append(r["kind"])
    if re.search(r"w / |prod g| @ t=[^.]{0,20}visit|(ate|rr|or|att) arm|ey_regimen\[[^\]]*\], visit",t): inner.append(r["kind"])
L.sort(reverse=True)
print("withheld estimates with cautions",w,len(set(wk)),sorted(set(wk))[:12])
print("lines: top",L[:12],"median",L[len(L)//2]); print(sum(x>20 for x,_ in L),sum(x>40 for x,_ in L))
print("repeat blocks",len(dup),dup[:10]); print("inner",len(inner),inner[:10])
