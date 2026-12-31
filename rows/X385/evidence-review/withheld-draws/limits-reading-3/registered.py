import sys, json, gzip, sqlite3
from pathlib import Path
from unittest.mock import patch
here=Path(__file__).parent
sys.path.insert(0,str(here/"replay"))
import replay as r, streams, reduce_gates as g, sampled, extend, holds
out=here/"synthetic"
out.mkdir(exist_ok=True)
d=json.loads(sqlite3.connect(here/"controls4.sqlite").execute("select data from saved where caseid='both'").fetchone()[0])
seen=[]
def read(self,row,loss,exact=False):
    assert exact and loss=={(row["family"],row["cell"]):{23}}
    seen.append(row["cell"])
    return True,True,True
for slug in sorted(r.withheld.CLUSTERED):
    jobs=[s for s in r.shards() if s["study"]==slug]
    cells=set()
    for s in jobs:
        with gzip.open(out/(r.name(s)+".jsonl.gz"),"wt") as f:
            n=0
            for i,primary,key,seed,loop,rows in streams.binding(slug,int(s["start"]),int(s["end"])):
                assert primary and len(rows)==1
                row=rows[0]
                assert row["class"]=="A" and row["state"]=="closed"
                cells.add((row["family"],row["cell"]))
                on={"cpu":1}
                if i==23:
                    on.update(withheld={"name":row["cell"],"status":"constant_node_plugin"},diagnostic_rows=d["on"]["rows"],rows=[],moved=dict.fromkeys(r.withheld.ROWS,"constant_node_plugin"))
                f.write(json.dumps(dict(study=slug,index=i,known=True,primary=True,streams=[row["stream"]],classes=["A"],cells=list(cells),flag=i==23,on=on))+"\n")
                n+=1
            assert n==int(s["keys"])
    with patch.object(sampled.Study,"read",read):
        items=list(g.study_rows(slug,jobs,out,set()))
    assert set(seen)==r.withheld.ROWS and len(seen)==2 and all(i["withheld"] for i in items)
    assert not extend.plan(items,jobs,out)
    print(slug,len(cells),"primary stream",len(seen),"exact readings, no extension")
    seen.clear()

