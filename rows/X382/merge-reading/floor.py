exec(open('scratch/check.py').read().split('snap=')[0])
from cleverly.inference.cluster import effective_clusters
def count(x,keep):
    d=law('40')
    d.loc[d.g==0,'wt']=x
    if tree=='main': d.loc[d.wt==0,'Y2']=0.
    if not keep: d=d[d.wt>0]
    w=d.wt.to_numpy()
    return effective_clusters(d.g.to_numpy(),weights=w*(len(w)/w.sum())).effective
base=np.sqrt(np.roots([38.5,-78,19.5]).max())
print(base)
for x in [base-1e-6,base+1e-6,*[base+i*np.spacing(base) for i in range(-64,65)]]:
    counts=[count(x,b) for b in (True,False)]
    if abs(x-base)<1e-7 and (counts[0]<39.5)==(counts[1]<39.5): continue
    print('weight',repr(float(x)),'K',counts)
    d=law('40')
    d.loc[d.g==0,'wt']=x
    if tree=='main': d.loc[d.wt==0,'Y2']=0.
    for df in (d,d[d.wt>0].reset_index(drop=True)):
        info,nums,_=run('40',df)
        print(next(iter(info.values())),next(iter(nums.values())))
    if abs(x-base)<1e-7: break
for case in (() if tree=='main' else ('plain','hazard','sdr')):
    d=law(case)
    d.loc[(d.A==1)&(d.wt>0),['Y1','Y2']]=0.
    for df in (d,d[d.wt>0].reset_index(drop=True)):
        info,nums,_=run(case,df)
        print(case,info,nums)

