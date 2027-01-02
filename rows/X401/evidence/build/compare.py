import json,sys
a,b=[list(map(json.loads,open(f))) for f in sys.argv[1:]]
counts=[0]*4
for old,new in zip(a,b,strict=True):
    k=new['label']
    assert old['label']==k and old['items'].keys()==new['items'].keys()
    assert old['cov']==new['cov'],k
    if not any(e['hit'] for e in new['items'].values()):
        assert old['warnings']==new['warnings'],k
        counts[0]+=1
    for name,y in new['items'].items():
        x=old['items'][name]
        counts[1]+=1
        for field in ['numeric','curve']:
            assert x[field]==y[field],(k,name,field,x,y)
        if not y['hit']:
            assert x==y,(k,name,x,y)
            counts[2]+=1
        else:
            assert not y['shown']
            counts[3]+=x['shown']
    print(k,'pass')
print(len(a),'fits. Unaffected fits, estimates, unaffected estimates, newly withheld',counts)
