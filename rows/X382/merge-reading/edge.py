exec(open('scratch/check.py').read().split('snap=')[0])
from cleverly.inference.node_variance import _significant
old=seq._iterated_mass
def observe(f,s):
    order,mass=old(f,s)
    if f.regimen.label=='a':
        pos=mass>0
        print('n',len(order),'order',np.unique(order[pos]).tolist(),'cuts',np.unique(_significant(order[pos])).tolist())
    return order,mass
seq._iterated_mass=observe
for delta in [1e-9]:
    d=law('edge')
    d=pd.concat([d,d.tail(37)],ignore_index=True)
    if len(sys.argv)>2: d.loc[d.wt==0,'Y2']=0.
    d.loc[d.wt>1,'wt']=1+delta
    print('delta',delta)
    for df in (d,d[d.wt>0].reset_index(drop=True)):
        info,nums,_=run('edge',df)
        if not nums: print(info); break
        print(next(iter(info.values())),next(iter(nums.values())))

