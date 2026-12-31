from bridge import *
import runpy,warnings
t=runpy.run_path('tmle/tests/unit/test_constant_level.py')
data=t['panel']()
data.loc[data.index>=80,'W']=0
def design(label,time,h):
    v,w=np.asarray(h['V'],int),np.asarray(h['W'],int)
    if label=='r': return x[np.where(w,3,v)]
    return x[np.where(w,4+v,2)]
original=new._row_support
for order in ([0,5,1,4],):
    z=data.loc[order+data.index.difference(order).tolist()].reset_index(drop=True)
    a=np.stack([design(l,1,z) for l in ('r','never')],1).reshape(-1,4)
    ids=np.unique(a,axis=0,return_index=True)[1]
    print(piv(a),a[piv(a)[0]],a[piv(a)[1]])
    print('ratio',abs(np.linalg.pinv(a)[0,a[:,1]==1][0])/abs(np.linalg.pinv(a)[0]).max())
    for fn in (old._row_support,original):
        def wrap(b,*args):
            g,l,u=fn(b,*args)
            print('loaded',l[:,0,0].sum(),np.unique(g).size,u)
            return g,l,u
        new._row_support=wrap
        msm=t['MSM'](design=design,terms=('first','second','third','fourth'),design_kind='known',link='identity')
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            r=t['fit'](z,msm=msm)
        e=r.estimates['msm_regimen[first]']
        print(t['held'](r),e.psi,e.ci if e.supplies_inference else None,e.supplies_inference)
    new._row_support=original

