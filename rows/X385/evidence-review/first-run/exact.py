import json,sqlite3,sys,collections,traceback,warnings;warnings.filterwarnings("ignore")
from importlib import import_module
from multiprocessing import Pool
B="x385-replay-backup/"
import streams
from reduce_gates import decide
from sampled import Study
items=[json.loads(l) for l in open(B+"assessment.jsonl")]; tasks=json.load(open(B+"queue.json"))
def go(slug):
    db=sqlite3.connect("/tmp/q1.sqlite"); own={}; ids={}
    for t,v in tasks.items():
        if v["study"]!=slug: continue
        n=db.execute("select count(*) from flags where stream=?",(t,)).fetchone()[0]
        if n<v["count"]: continue
        ids[t]=set(v["flags"])|{i for i,d in db.execute("select i,data from flags where stream=?",(t,)) if json.loads(d)["flag"]}
        for c in v["cells"]: own[tuple(c)]=t
    out=[];st=None
    for a in items:
        if a["state"]!="step 2" or a["row"]["study"]!=slug: continue
        r=a["row"]
        try:
            src={tuple(s["cell"]):own[(s["primary"],*s["cell"])] for s in a["sources"]}
        except KeyError: out.append((slug,r["family"],r["cell"],"WAIT")); continue
        try:
            st=st or Study(*(import_module("tests.studies."+m) for m in streams.modules[slug]))
            v=st.read(r,{q:ids[t] for q,t in src.items()},True)
            out.append((slug,r["gate"],r["family"],r["cell"],r["role"],r["draws"],[len(ids[t]) for t in src.values()],decide(a,v,exact=True),a["miss"],a["omit"]))
        except Exception as e: out.append((slug,r["family"],r["cell"],"ERR",repr(e)[:200]))
    return out
if __name__=="__main__":
    with Pool(4) as p:
        for o in p.imap_unordered(go,sorted({v["study"] for v in tasks.values()}),chunksize=1):
            for x in o: print(*x,flush=True)
