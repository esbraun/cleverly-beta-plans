from pathlib import Path
import json, sys, shutil
from types import SimpleNamespace
from unittest.mock import patch
root=Path(__file__).parent
sys.path.insert(0,str(root/"replay"))
import replay as r, holds
sys.modules["resource"]=SimpleNamespace(setrlimit=lambda *_:None,RLIMIT_CPU=1,RLIM_INFINITY=-1)
def folder(name):
    d=root/name
    d.mkdir(exist_ok=True)
    return d
r.OUT=folder("empty")
with patch.object(r,"execute") as execute,patch.object(sys,"argv",["driver","screen",r.shards()[0]["study"],"0"]):
    try: r.main()
    except AssertionError as e: print("null",e,"execute",execute.call_count)
    else: raise AssertionError
plan=r.follow()
old=r.HERE
r.HERE=folder("budget-input")
shutil.copyfile(old/"shards.csv",r.HERE/"shards.csv")
for spent in [360000,575500]:
    plan["first_run_cpu_seconds"]=spent
    (r.HERE/"follow-up.json").write_text(json.dumps(plan))
    r.OUT=folder("trial"+str(spent))
    print("shards",len(r.shards()),"cap",r.cap())
    with patch.object(r.time,"process_time",return_value=10):
        for i in range(18):
            try: b=r.Budget()
            except holds.BudgetStop:
                print("stop at attempt",i+1)
                break
            total=spent+b.db.execute("select sum(n) from cpu").fetchone()[0]
            assert total<=576000
            if i==0: b.db.close(); continue
            b.tick(True)
            b.db.close()
        print("last reservation incl first",total)
