"""Does the built branch's study code record a draw that the rule withholds? One or two draws a study and cell group."""
import collections,glob,gzip,json,sqlite3,sys,warnings;warnings.filterwarnings("ignore")
from multiprocessing import Pool
import streams
def want():
    w=collections.defaultdict(dict)
    for b in ("x385-replay-backup","x385-replay2-backup"):
        for f in glob.glob(f"{b}/*.jsonl.gz"):
            for l in gzip.open(f,"rt"):
                if '"withheld"' in l:
                    d=json.loads(l)
                    if "withheld" in d["on"]: w[d["study"]].setdefault((d["primary"],d["on"]["withheld"]["name"]),(d["index"],d["cells"]))
    for s in ("fold","opt-regret"):
        for i,x in sqlite3.connect(f"/tmp/w/rep/{s}.sqlite").execute("select id,data from draws"):
            d=json.loads(x)
            if "withheld" in d["on"]: w[d["study"]].setdefault((d["primary"],d["on"]["withheld"]["name"]),(d["index"],json.loads(i)[3]))
    return w
def go(a):
    slug,(i0,cells)=a; cells=sorted(map(tuple,cells))
    for i,phase,key,seed,loop,rows in streams.binding(slug,i0,i0+1):
        if sorted({(r["family"],r["cell"]) for r in rows})!=cells: continue
        try:
            x=loop["draw"](key) if loop["draw"] else None; v=loop["fit_one"](key,x)
            return slug,i0,cells[0],"ok"
        except Exception as e: return slug,i0,cells[0],type(e).__name__+" "+str(e)[:130]
    return slug,i0,cells[0],"NOT FOUND"
if __name__=="__main__":
    with Pool(4) as p:
        for o in p.imap_unordered(go,[(s,v) for s,d in want().items() for v in d.values()]): print(*o,flush=True)
