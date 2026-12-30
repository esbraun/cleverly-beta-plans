import json,glob,collections
R='/tmp/x337p/extra/'; c=collections.defaultdict(lambda:[0,0,0,0.,1.,0.])
for f in glob.glob(R+'head-*.json'):
    g=f.replace('head-','base-')
    try: h=json.load(open(f));b=json.load(open(g))
    except Exception: continue
    q=c[h['key'][0]]; q[0]+=1; q[4]=min(q[4],h['approach']); q[2]+=h['approach']<5e-4; q[5]+=h['seconds']
    if 'theta' in h['v']: d=max(abs(x-y) for x,y in zip(h['v']['theta'],b['v']['theta'])); fl=0
    else: d=max(abs(h['v'][e][0]-b['v'][e][0])/b['v'][e][1] for e in b['v']); fl=sum(h['v'][e][2]!=b['v'][e][2] for e in b['v'])
    q[1]+=d>1e-9; q[3]=max(q[3],d)
for k,v in sorted(c.items()): print(k,'draws',v[0],'moved',v[1],'near',v[2],'max %.2g'%v[3],'closest %.2g'%v[4],'s/draw %.1f'%(v[5]/v[0]))
