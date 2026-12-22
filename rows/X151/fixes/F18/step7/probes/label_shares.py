import glob,numpy as np
from scipy import stats
from scipy.stats import beta
S='<scratch>'
def load(c):
    ds=[np.load(f) for f in sorted(glob.glob(S+f'/allu/**/{c}/*.npz',recursive=True))]
    return {f:np.concatenate([d[f] for d in ds]) for f in ds[0].files if ds[0][f].ndim==2}
cp=lambda x,n:(beta.ppf(.005,x,n-x+1) if x else 0,beta.ppf(.995,x+1,n-x) if x<n else 1)
Z={c:load(c) for c in('iid_equal100','iid_equal100_noid','ct_equal100')}
E=['ate','ey1','ey0','att'];FL=[20,20,20,24]
for j,e in enumerate(E):
    sh={c:np.mean((z['lab'][:,j]==0)) for c,z in Z.items()}
    law=((sh['iid_equal100']+sh['iid_equal100_noid'])/2+sh['ct_equal100'])/2
    print('3a read on the LABEL',e,{k:round(v,5) for k,v in sh.items()},'law',round(law,5))
z=Z['ct_equal100']
for j,e in enumerate(E):
    k=(z['lab'][:,j]==1)&(z['c_lab'][:,j]>=FL[j]); g=lambda f:z[f][:,j][k]; n=k.sum()
    c=lambda lo,hi:((lo<=g('truth'))&(g('truth')<=hi)).sum()
    out=[('shipped',c(g('lo'),g('hi')),g('hi')-g('lo')),('raw',c(g('raw_lo'),g('raw_hi')),g('raw_hi')-g('raw_lo')),('row_factor',c(g('row_factor_lo'),g('row_factor_hi')),g('row_factor_hi')-g('row_factor_lo'))]
    print(e,n)
    for nm,x,w in out: print('  ',nm,round(x/n,4),tuple(round(v,3) for v in cp(x,n)),'median width',round(np.median(w),3))
u=np.unique(np.concatenate([np.where((z['lab'][:,j]==1)&(z['c_lab'][:,j]>=FL[j]))[0] for j in range(4)])); print('replicates with any',len(u))
