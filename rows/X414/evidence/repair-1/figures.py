from read import *
import bisect,math,functools
@functools.lru_cache(10)
def data(f):
 rows=[]
 ss=studies(f)
 if f!='red-cells.md':
    for g in re.findall(r'\]\(([\w-]+\.md)', ' '.join(t for i,t in p.items() if items[i][0]==f)):
        if g in pages and g!='red-cells.md':ss+=studies(g)
 for s in dict.fromkeys(ss):
    for name in ('equivalence','performance-tests','properties','summary','cells','calibration','references','attempts','rmse-comparison','reported-cells'):
        path=C/s/(name+'.csv')
        if not path.is_file():continue
        for j,line in enumerate(csv.reader(path.open()),1):
            if j==1:header=line;continue
            for h,x in zip(header,line):
                try:y=float(x)
                except ValueError:continue
                if math.isfinite(y):rows.append((y,f'{s}/{name}:{j}/{h}'))
 return sorted(rows)
def report(out):
 print('Candidate numeric matches only. A matching value does not establish the correct cell, metric or scenario.',file=out)
 for i,(f,t) in items.items():
    if i!=323:t=p[i]
    rows=data(f)
    misses=[]
    for k in dict.fromkeys(re.findall(r'(?<![\w.])[-−+]?\d+(?:,\d{3})*(?:\.\d+)?(?:e-\d+)?%?',t)):
        v=k.replace(',','').replace('−','-').rstrip('%')
        x=float(v);d=0.500001*10**(-len(v.partition('.')[2]))
        if 'e' in v:d=abs(x)*1e-6
        if '%' in k:x/=100;d/=100
        a=bisect.bisect_left(rows,(x,))
        z=min(rows[max(0,a-1):a+1],key=lambda r:abs(r[0]-x),default=(math.inf,''))
        if abs(z[0]-x)<=d:ref=z[1]
        else:
            raw=orig[f].split('## Scope of the checks')[0] if i!=323 else ''
            ns=[j for j,l in enumerate(raw.splitlines(),1) if l.startswith('|') and k in l]
            ref='page table:'+str(ns[0]) if ns else 'unresolved'
            if not ns:misses.append(k)
        print(i,k,ref,file=out)
    if misses:print(i,*misses)
if __name__=='__main__':
 with (folder/'numbers.txt').open('w') as out:report(out)
