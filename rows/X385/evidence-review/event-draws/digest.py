import json,glob,collections
L={k:(h,int(c)) for k,h,c in (l.split() for l in open('../../evidence/contrasts-build/now.tsv').read().splitlines())}
t=collections.defaultdict(lambda:[0,0,0,0])
for f in sorted(glob.glob('before-*.jsonl')):
    for l in open(f):
        r,c,i,v=json.loads(l)
        if c=='hazard': print(c,i,v); continue
        h,cv=L[f'{c}/{i}']; x=t[c]; x[0]+=1; x[1]+=v['digest']!=h; x[2]+=v['row']['covered']!=cv; x[3]+=(v['digest']=='lost')!=(h=='lost')
for k,x in t.items(): print(k,'n, digest differs, cover differs, lost differs',x)
