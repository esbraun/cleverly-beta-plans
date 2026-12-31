import sys, sqlite3, json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
root=Path(__file__).parent
sys.path.insert(0,str(root/"replay"))
import replay as r, test_checkpoint as tc
r.OUT=root/"checkpoint"
meta=json.loads((r.OUT/r.name(tc.SHARD)).with_suffix(".json").read_text())
st=meta["stamp"]
for key in ("follow-up.json","withheld.py","replay.py"):
    changed=dict(st,readers=st["readers"].copy())
    del changed["readers"][key]
    try:r.check(tc.SHARD,changed)
    except AssertionError:print("reject missing stamp field",key)
    else:raise AssertionError
r.HERE=root/"budget-input"
sys.modules['resource']=SimpleNamespace(setrlimit=lambda *_:None,RLIMIT_CPU=1,RLIM_INFINITY=-1)
for name in ('a','b'):
    r.OUT=root/("independent-"+name)
    r.OUT.mkdir()
    with patch.object(r.time,"process_time",return_value=10) as timer:
        b=r.Budget()
        timer.return_value=260
        b.tick(True)
        print(name,len(r.shards()),"shards",b.db.execute("select sum(n) from cpu").fetchone()[0],"seconds")
        b.db.close()
print("outside brief",r.follow()["first_run_cpu_seconds"]+2*260)
