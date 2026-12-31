import json,struct
from pathlib import Path
from collections import Counter
p=Path(__file__).parent
def rows(name):
    return json.loads((p/(name+'.json')).read_text())
def val(x):
    return struct.unpack('<d',bytes.fromhex(x))[0]
m=rows('tmle')
for side in ('before','main'):
    s=rows(side)
    counts=Counter()
    for case,data in s.items():
        assert data.keys()==m[case].keys()
        different=Counter()
        for key,r in data.items():
            t=m[case][key]
            assert r.keys()<=t.keys()
            delta={k for k in r if r[k]!=t[k]}
            if side=='main':
                allowed={'ci','std_error','pvalue','scale'} if val(t['added']) else set()
                assert delta==allowed,(case,key,delta)
            elif 'node' in t:
                assert t['decision']==r['node'] and t['binomial']==r['weights']
                assert delta<={'node','weights','variance','std_error','ci','pvalue','hidden','added'}
                if val(t['added']):
                    assert t['ci']==r['ci'] and t['std_error']==r['std_error'] and t['pvalue']==r['pvalue']
            else:
                assert not delta,(case,key,delta)
            different.update(delta)
            counts.update(r.keys()-delta)
            if case in ('iterative','one_step') and key.startswith('ate') and 't=1' not in key:
                assert val(t['added'])>0 and val(t['node'])>val(t['decision'])>0
                assert val(t['gross'])-val(t['node'])==val(t['added'])
                if side=='before':
                    assert t['gross']==r['gross']
                    print(case,key,'SE',val(t['std_error']),'node',val(t['node']),'added',val(t['added']))
        print(side,case,len(data),'changed',dict(different))
    print('equal',dict(counts))
print('All comparisons passed')
