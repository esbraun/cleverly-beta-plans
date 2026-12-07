import json,glob,os
rows=[]
for side in ("before","after"):
    for f in sorted(glob.glob(f'rows/X137/ladder/{side}/*/record.json')):
        r=json.load(open(f)); name=f.split('/')[-2]
        fits=r['fits'][1:] or r['fits']
        if not fits:
            rows.append((name,side,r['peak_rss']/1e9,0.0,None,'killed:'+r['status'])); continue
        pk=max(x['peak_above_data'] for x in fits)
        rows.append((name,side,pk/1e9,pk/r['design_bytes'],r['warm']['wall']['median'] if r.get('warm') else None, json.dumps(r.get('estimates'),sort_keys=True)))
by={}
for n,s,*v in rows: by.setdefault(n,{})[s]=v
for n,d in sorted(by.items()):
    b=d.get('before'); a=d.get('after')
    f=lambda x: f"{x[0]:6.2f}GB {x[1]:6.1f}d {x[2] or 0:7.1f}s" if x else " "*26
    same = (b[3]==a[3]) if (a and b) else None
    print(f"{n:22s} before {f(b)} | after {f(a)} | estimates equal: {same}")
