import json,os
root='/tmp/x337p/reach/head'; K=json.load(open('/tmp/x337p/reach/keys.json')); out={}
done=[l.split()[0] for l in open('/tmp/x337p/reach/head.log') if l.strip().endswith('s')]
for s in done:
    own=[]; rest=[]
    for f in sorted(os.listdir(f'{root}/{s}')):
        x=json.load(open(f'{root}/{s}/{f}')); l,p=f[:-5].split('-'); (own if (x['approach'] is not None and x['approach']<2e-3) or x.get('few_events') else rest).append([int(l),int(p)])
    out[s]=own+rest[::max(1,len(rest)//5)][:5]   # five far draws as a check of the argument
json.dump(out,open('/tmp/x337p/reach/basekeys.json','w')); print(len(out),sum(map(len,out.values())))
