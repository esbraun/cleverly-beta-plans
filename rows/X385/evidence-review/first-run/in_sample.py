"""Which cells of non_exceptional does the built package withhold? Use: insample.py DRAWS. Run on the build."""
import sys,collections,warnings;warnings.filterwarnings("ignore")
from multiprocessing import Pool
from tests.studies import learned_rule_in_sample_properties as p
def one(k):
    try: rows=p._replication(k,p._draw(k))
    except Exception as e: return [("ERR",repr(e)[:200])]
    return [(r["cell"],bool(r.get("withheld",0)),int(r["covered"])) for r in rows]
if __name__=="__main__":
    ks=[k for k in p._payloads(p.STUDY,int(sys.argv[1])) if "interval_calibration" in str(k) and "non_exceptional" in str(k)]
    print(len(ks))
    c=collections.Counter()
    with Pool(4) as q:
        for o in q.imap_unordered(one,ks,chunksize=4): c.update(o)
    for k,v in sorted(c.items(),key=str): print(k,v)
