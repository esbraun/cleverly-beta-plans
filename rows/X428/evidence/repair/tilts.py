import json
from pathlib import Path
root=Path(__file__).parent
hits=0
for a,b in zip((root.parent/'join/tmle.jsonl').read_text().splitlines(),(root/'matrix.jsonl').read_text().splitlines(),strict=True):
    old,new=json.loads(a),json.loads(b)
    assert old[:3]==new[:3] and old[5]==new[5]
    for col in (3,4):
        for k,v in old[col].items():
            if old[0] and k.split('/')[-1].split('[')[0]=='par' and (col==3 or k.startswith('0.0/')):
                assert v[0]==new[col][k][0]
                continue
            assert v==new[col][k], (old[:3],k)
            if col==4 and old[0] and k.split('/')[-1] in ('par','paf') and not k.startswith('0.0/'):hits+=1
assert hits==40
print('Clustered nonzero limits and statuses identical',hits)
