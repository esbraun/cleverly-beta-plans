import sys,sqlite3
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.append("driver/rows/X385/replay")
import replay,extend,holds
out=replay.OUT=Path("scratch/budget")
out.mkdir()
db=sqlite3.connect(out/"budget.sqlite")
db.execute("create table cpu(n real)")
db.execute("insert into cpu values(394500)")
db.commit()
def used():return db.execute("select sum(n) from cpu").fetchone()[0]
limits=SimpleNamespace(setrlimit=lambda *a:None,RLIMIT_CPU=0,RLIM_INFINITY=-1)
with patch.dict(sys.modules,resource=limits),patch.object(replay.time,'process_time',return_value=10) as cpu:
    jobs=[replay.Budget() for _ in range(4)]
    print("four reservations",used())
    jobs[0].db.close()
    cpu.return_value=250
    jobs[1].tick()
    print("renewed",used())
    assert used()<=396000
    for job in jobs[1:]:
        job.tick(True)
        job.db.close()
    assert used()==394500+310+750
    cpu.return_value=10
    b=replay.Budget()
    print("resume",used(),"extension available",extend.available(b))
    assert extend.available(b)==430
    cpu.return_value=230
    b.tick()
    assert used()==396000
    try: replay.Budget()
    except holds.BudgetStop: print("stopped",used(),(out/"STOP").exists())
    else: raise AssertionError
