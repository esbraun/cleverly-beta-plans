import json, sys, math
a=[json.loads(l) for l in open(sys.argv[1])]; b=[json.loads(l) for l in open(sys.argv[2])]
assert [x['key'] for x in a]==[x['key'] for x in b]
worst=0.0; diff_keys=[]; n=0
for x,y in zip(a,b):
    assert x['r'].keys()==y['r'].keys(), x['key']
    for k in x['r']:
        if 'seconds' in k: continue
        u,v=x['r'][k],y['r'][k]; n+=1
        if isinstance(u,float) and isinstance(v,float):
            r=abs(u-v)/max(abs(u),abs(v),1e-300) if u!=v else 0.0
            worst=max(worst,r)
            if r>1e-10: diff_keys.append((x['key'],k,u,v))
        elif u!=v: diff_keys.append((x['key'],k,u,v))
print(len(a),'keys',n,'readings; worst rel diff',worst,'; over 1e-10 or unequal:',len(diff_keys))
for d in diff_keys[:10]: print(d)
