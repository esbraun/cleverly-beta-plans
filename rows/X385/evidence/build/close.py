"""Collect the final run summaries without local paths or repeated tracebacks."""
import json
from pathlib import Path

here=Path(__file__).parent
def failures(name):
    data=Path('tmp',name+'.log').read_text(encoding='utf8')
    result={line.split(' ',1)[1].split('@')[0] for line in data.splitlines() if line.startswith(('FAILED tests/', 'ERROR tests/'))}
    print(name,data.splitlines()[0],data.splitlines()[-1])
    return result
initial=failures('floor385a')|failures('static385b')
assert not failures('repair385b')
assert not failures('static385c')
base=failures('floorbase385')
assert len(base)==16 and base<=initial
for key in sorted(initial):
    print('same on BASE' if key in base else 'new test repaired' if key.endswith('::test_final_floor_inheritance') else 'passes on BASE, repaired',key)
assert len(initial-base)==5
a,b=[json.loads((here/f'labels-{name}.json').read_text()) for name in ('base','tmle')]
assert a.keys()==b.keys()
for k in a:assert a[k]['bits']==b[k]['bits']
print('bits matched',len(a))
for field in ('floor','status','support','reason'):
    print(field,'changes',sum(a[k][field]!=b[k][field] for k in a))

