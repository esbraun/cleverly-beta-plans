"""Rebuild every capability case at JOIN. Do not call the random study generator."""
import gc, json, os
from pathlib import Path
from tests.studies import cautions_replay as r
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/'src')
root=Path(os.environ['W'])
old=dict(map(json.loads,(root/'records').read_text().splitlines()))
assert len(r.KINDS)==253
parent=Path.cwd().name=='part3'
changed=set((root/'deltas').read_text().splitlines()) if parent else set()
with (root/('control' if parent else 'fresh')).open('w') as out:
    for i,(key,k) in enumerate(r.KINDS.items()):
        if parent and key not in changed: continue
        rows=[]
        r.snapshot(k.fit,k.arguments,False,rows)
        record=json.dumps([key,rows],default=float)
        print(record,file=out,flush=True)
        if old[key]!=json.loads(record)[1]:
            print(key,flush=True)
        if i%10==0: gc.collect()
