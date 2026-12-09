import json,os
main={tuple(r['spec']):r for r in json.load(open('/tmp/x137/pred/main.json'))}
fin={tuple(r['spec']):r for r in json.load(open('/tmp/x137/pred/final.json'))}
def peak(side,cell):
    f=f'/tmp/x137/ladder/{side}/{cell}/record.json'
    if not os.path.exists(f): return None
    r=json.load(open(f)); fits=r['fits'][1:] or r['fits']
    return max(x['peak_above_data'] for x in fits)
cells={'im-R0':(100000,100,'iterated_mean',False,True),'hz-R0':(100000,100,'hazard',False,True),
'im-n300k':(300000,100,'iterated_mean',False,True),'hz-n300k':(300000,100,'hazard',False,True),
'im-p20':(100000,20,'iterated_mean',False,True),'hz-p20':(100000,20,'hazard',False,True),
'im-pooled-R0':(100000,100,'iterated_mean',True,True),'hz-pooled-R0':(100000,100,'hazard',True,True),
'im-pooled-cf0-n30k':(30000,100,'iterated_mean',True,False),'hz-pooled-cf0-n30k':(30000,100,'hazard',True,False)}
print('| cell | before: predicted, peak, ratio | after: predicted, peak, ratio |')
print('| --- | --- | --- |')
fmt=lambda p,k: f"{p/1e9:.2f} GB, {k/1e9:.2f} GB, {p/k:.2f}" if (p and k) else (f"{p/1e9:.2f} GB, not run" if p else "n/a")
for c,s in cells.items():
    pb=main.get(s,{}).get('predicted'); pa=fin[s]['predicted']
    print(f"| `{c}` | {fmt(pb,peak('before',c))} | {fmt(pa,peak('after',c))} |")
