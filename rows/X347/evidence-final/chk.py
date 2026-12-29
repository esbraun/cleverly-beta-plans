import json,sys,collections
C=collections.Counter(); bad=[]
for l in open(sys.argv[1]):
    try: x=json.loads(l)
    except Exception: continue
    o,c=x["or"],x["c"]
    if isinstance(c,str):
        k="REFok" if c.startswith("REF") and "refuse" in o.values() else c[:90]; C[k]+=1
        if not k=="REFok" : bad.append((x["s"],c[:260],o))
        continue
    if "refuse" in o.values(): C["MISSED REFUSAL"]+=1; bad.append((x["s"],"missed",o,x["o"]))
    for k,v in o.items():
        psi,st,ci,_=c[k]
        if v in("0","1"): ok=psi==float(v) and ci is None and st in("out_of_range_plugin","constant_node_plugin")
        elif v in("0x","1x"): ok=ci is None and st in("separated_score_plugin","constant_node_plugin")
        else: ok= True
        C[v,st if v!="-" else ("ci" if ci else st),ok]+=1
        if not ok: bad.append((x["s"],k,v,c[k],x["o"]))
        if v=="-" and ci and (psi<1e-4 or psi>1-1e-4): bad.append((x["s"],"near bound",k,c[k][:2],x["o"]))
for k,v in C.items(): print(v,k)
for b in bad[:int(sys.argv[2]) if len(sys.argv)>2 else 12]: print(b)
