import sys; sys.path[:0]=[__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','probes')]
import numpy as np, screen as s
raw=s.solve_bounded_mechanism
def norm(i,g,h,w,bounds):
    c=np.average(abs(h),axis=0,weights=w); c=np.where(c>0,c,1.)
    return raw(i,g,h/c,w,bounds=bounds)
designs=s.designs
part,of=int(sys.argv[1]),int(sys.argv[2]); reps=range(1,33)
out={}
for index,name in enumerate(designs,1):
    if index%of!=part: continue
    R=range(1,33) if name not in('cn','200-2-d') else list(range(1,33))+list(range(101,229))
    res={k:[] for k in ('B','C','Bn','Cn','Bsmall','Bsmalln')}
    for j in R:
        d,truth,p=s.sample(name,7422937180000+10000*index+j); w,keys=s.inputs(name,d,p)
        for k in res:
            s.solve_bounded_mechanism=norm if k.endswith('n') else raw
            x=d.assign(Y=d.Y*.002) if 'small' in k else d
            r=s.fit(x,w,keys,k[0]=='C'); f=500. if 'small' in k else 1.
            res[k].append((r[0]*f-truth,r[3]>1e-10,r[2]))
    print(name,len(R),*[f"{k}: rmse {np.sqrt(np.mean([a[0]**2 for a in v])):.5f} miss {sum(a[1] for a in v)} >20 {sum(a[2]>20 for a in v)} |" for k,v in res.items()],flush=True)
