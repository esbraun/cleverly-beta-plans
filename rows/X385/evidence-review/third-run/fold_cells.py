"""In the flagged draws of learned-rule-fold-covariance, which estimates does the built package withhold?

Use: fold_cells.py SCREEN.sqlite EXTENDED.sqlite OUT.json, on a checkout of the built package.
The study's reader refuses a withheld estimate, so this keeps the status in its place.
"""
import collections,json,sqlite3,sys,warnings;warnings.filterwarnings("ignore")
from multiprocessing import Pool
from types import SimpleNamespace
from tests.studies import _learned_rule_fold_covariance_law as law, learned_rule_fold_covariance_properties as p
NEW={"constant_node_plugin","constant_arm_cell_plugin"}
def reading(estimate,truth):
    return SimpleNamespace(status=estimate.inference if not estimate.supplies_inference else "")
law.reading=reading
def one(k):
    m=law.measured(law.CELLS[k[0]],p._draw(k),k[4])
    return k[0],k[1],{t:r.status for t,r in m.readings.items()},{t:r.status for t,r in m.calls.items()}
if __name__=="__main__":
    want=set()
    for i,d in sqlite3.connect(sys.argv[1]).execute("select id,data from draws"):
        d=json.loads(d); c=json.loads(i)[3]
        if d["flag"] and not d["primary"]: want.add((c[0][1].split("__")[0],d["index"]))
    for c,i,d in sqlite3.connect(sys.argv[2]).execute("select cell,i,data from flags"):
        if json.loads(d)["flag"] and "__" in c: want.add((c.split("__")[0],i))
    ks=[k for k in p.payloads() if (k[0],k[1]) in want]; assert len(ks)==len(want),(len(ks),len(want))
    out=collections.defaultdict(lambda:{"new":[],"old":[]}); calls=collections.defaultdict(lambda:{"new":[],"old":[]}); n=collections.Counter()
    with Pool(4) as q:
        for s,i,a,b in q.imap_unordered(one,ks,chunksize=4):
            n[s]+=1
            for src,dst in ((a,out),(b,calls)):
                for t,v in src.items():
                    e=dst[f"{s}__{t}"]
                    if v: e["new" if v in NEW else "old"].append(i)
    json.dump({"readings":out,"calls":calls},open(sys.argv[3],"w"))
    print(dict(n))
    for name,d in (("",out),("contrast() ",calls)):
        for c,v in sorted(d.items()): print(name+c,"new",len(v["new"]),"old",len(v["old"]))
