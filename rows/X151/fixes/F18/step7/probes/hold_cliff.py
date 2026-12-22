import glob,numpy as np
S='<scratch>'
import sys; S=sys.argv[1] if len(sys.argv)>1 else S
ds=[np.load(f) for f in sorted(glob.glob(S+'/allu/**/ct_equal100/*.npz',recursive=True))]
z={f:np.concatenate([d[f] for d in ds]) for f in ds[0].files if ds[0][f].ndim==2}
for j,e in enumerate(['ate','ey1','ey0','att']):
    for a,b in((1,1.9),(1.9,2),(2,2.1),(2,2.5),(2.5,4)):
        k=(z['c_fac'][:,j]>=a)&(z['c_fac'][:,j]<b)&(z['c_lab'][:,j]>=(24 if e=='att' else 20)); g=lambda f:z[f][:,j][k]
        if k.sum(): print(e,(a,b),'n',k.sum(),'width ratio %.2f'%np.median((g('hi')-g('lo'))/(g('raw_hi')-g('raw_lo'))),'df %.0f'%np.median(g('df')),'cover %.3f'%np.mean((g('lo')<=g('truth'))&(g('truth')<=g('hi'))))
