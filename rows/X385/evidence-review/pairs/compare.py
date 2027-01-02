import json,glob,collections,sys
t=collections.defaultdict(collections.Counter)
for f in sorted(glob.glob('readings/before-*.jsonl')):
    for l,m in zip(open(f),open(f.replace('before','after'))):
        _,c,i,a=json.loads(l); _,d,j,b=json.loads(m); assert (c,i)==(d,j)
        x=t[c]; x['n']+=1
        if c=='hazard': print(c,i,a['interval'],b['interval'],sorted(set(a['bands'])^set(b['bands']))); continue
        ai,bi=a['interval'],b['interval']; x['same']+=a['digest']==b['digest']
        if a['digest']!=b['digest']:
            k='lost' if ai and not bi else 'gained' if bi and not ai else 'moved'
            x[k]+=1; x[k+' cover %d->%d'%(a['row']['covered'],b['row']['covered'])]+=1
            if k=='moved': x['shorter']+=(bi[1]-bi[0])<(ai[1]-ai[0]); print(c,i,'length ratio',round((bi[1]-bi[0])/(ai[1]-ai[0]),5),a['row']['covered'],b['row']['covered'])
            else: print(c,i,k,ai,bi)
for k,v in t.items(): print(k,dict(v))
