import json,os
R='/tmp/x337p/wide/head';o={}
for s in sorted(os.listdir(R)):
    k=[]
    for f in sorted(os.listdir(f'{R}/{s}')):
        try: x=json.load(open(f'{R}/{s}/{f}'))
        except ValueError: continue
        if (x['approach'] is not None and x['approach']<5e-4) or 'DEFECT' in x['error']:
            l,p=f[:-5].split('-'); k.append([int(l),int(p)])
    if s=='learned-rule-arms': k=k[:40]
    if k: o[s]=k
json.dump(o,open('/tmp/x337p/wide/basekeys.json','w')); print({s:len(k) for s,k in o.items()})
