import json,collections
def load(p): 
    d={}
    for k in range(4):
        for l in open(f'{p}{k}.jsonl'): x=json.loads(l); d[x['i']]=x
    return d
o,n=load('old'),load('new'); T='ate_regimen[arm2 vs arm0 @ t=3]'
c=collections.Counter(); stay=[]
for i in range(1600):
    a,b=o[i],n[i]
    assert a['est'].keys()==b['est'].keys()
    c['warnings differ']+=a['warn']!=b['warn']
    for v in('est','rep'):
        for k in a[v]:
            x,y=a[v][k],b[v][k]
            for f in x:
                if x[f]!=y[f]: c[v,k,f]+=1
            if x['label']!=y['label']: c[v,k,x['label'],y['label']]+=1
            c[v,'target' if k==T else 'other','new',y['label']]+=1
    if b['est'][T]['label']!='supported': stay.append(i)
for k,v in c.items(): print(k,v)
print(stay)
