"""In the flagged draws of learned-rule-strata, which cells does the built package withhold? Run on the build."""
import sys,json,sqlite3,collections,warnings;warnings.filterwarnings("ignore")
from multiprocessing import Pool
from tests.studies import learned_rule_strata_properties as p
B="x385-replay-backup/"
def one(k):
    return [(r["cell"],int(r["replicate"]),int(r.get("withheld",0) or 0)) for r in p._replication(k,p._draw(k))]
if __name__=="__main__":
    t=json.load(open(B+"queue.json")); db=sqlite3.connect("/tmp/q1.sqlite"); want=set()
    for tok,v in t.items():
        s=json.loads(tok)
        if s[0]!="learned-rule-strata" or s[1]: continue
        ids=set(v["flags"])|{i for i,d in db.execute("select i,data from flags where stream=?",(tok,)) if json.loads(d)["flag"]}
        lab={c[2].removesuffix("__declared") for c in v["cells"]}; want|={(l,i) for l in lab for i in ids}
    ks=[k for k in p._payloads(p.STUDY,None) if k[0][0]=="interval_calibration" and any((l,k[0][2]) in want for l in (k[0][1]+"_all",k[0][1]))]
    print(len(ks),sorted({k[0][1] for k in ks}))
    out=collections.defaultdict(list)
    with Pool(4) as q:
        for o in q.imap_unordered(one,ks,chunksize=4):
            for c,i,w in o:
                if w: out[c].append(i)
                else: out.setdefault(c,[])
    json.dump({c:sorted(v) for c,v in out.items()},open("/tmp/w/rep/strata_cells.json","w"))
    for c,v in sorted(out.items()): print(c,len(v))
