"""Time a key on the changed path for each declared law and rung, all configurations."""
from routes import *
import routes as t
from tests.studies import few_cluster_point_estimands as f
from pathlib import Path
import json
t.enabled=True
file=Path(__file__).with_suffix(".txt")
done={tuple(json.loads(l)["key"]) for l in file.read_text().splitlines()} if file.exists() else set()
for key in f.keys():
    if key[1]!="projection_log_ratio" or key in done:continue
    start=time.process_time()
    frame=f.key_rows(key,stream="property",replicates=2)
    cpu=time.process_time()-start
    assert len(history)==4
    history.clear()
    rec=dict(key=key,rows=len(frame),lost=len(frame.attrs["lost"]),cpu=cpu)
    with file.open("a",newline="\n") as out:print(json.dumps(rec),file=out)
print("finished")
