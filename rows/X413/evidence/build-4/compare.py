import os, sys, json, hashlib
from pathlib import Path
from tests.studies import cautions_replay as r
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/'src')
r.controls()
r.planted_snapshots()
snap={}
for i,(key,k) in enumerate(r.KINDS.items()):
    if i%3:continue
    d=r.snapshot(k.fit,k.arguments,False)
    snap[key]=d
    print(key,'refused' if 'refusal' in d else 'returned',hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest(),flush=True)
root=Path.cwd().parent
if sys.argv[1]=='final':
    (root/'snap').write_text(json.dumps(snap))
    os.chdir(root/'part3')
    os.environ['PYTHONPATH']=str(Path.cwd()/'src')+':'+os.getcwd()
    os.execv(sys.executable,[sys.executable,__file__,'part3'])
else:
    a=json.loads((root/'snap').read_text())
    changed={k:r.difference(a[k],v) for k,v in snap.items() if a[k]!=v}
    print(len(snap),'cases',sum('refusal' in d for d in snap.values()),'refusals',len(changed),'changed',changed)
