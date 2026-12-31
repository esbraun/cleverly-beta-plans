from audit import *
import runpy,warnings
t=runpy.run_path('tmle/tests/unit/test_constant_level.py')
data=t['panel']()
data.loc[data.index>=80,'W']=0
def fit(design,names,data):
    a=np.stack([design(l,1,data) for l in ('r','never')],1)
    g,l,u=new._row_support(a,np.ones(len(a)),np.ones(a.shape[:2]),np.ones(a.shape[:2]))
    msm=t['MSM'](design=design,terms=names,design_kind='known',link='identity')
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        r=t['fit'](data,msm=msm)
    e=r.estimates['msm_regimen[first]']
    print(names,np.unique(g).size,l[:,:,names.index('first')].sum(0),e.psi,e.ci if e.supplies_inference else None,e.inference)
def columns():
    z=data.copy()
    z.loc[z.W==1,'Y']=5.
    f=1-1e-10
    d=7.5e-10
    x=np.array([[1,0,0,0],[f,d,0,0],[f,-d,0,0],[0,1,0,0],[0,0,1,1],[0,0,1,-1.]])
    for p in ([0,1,2,3],[1,0,2,3]):
        def design(label,time,h):
            v,w=np.asarray(h['V'],int),np.asarray(h['W'],int)
            return x[np.where(w,4+v,v) if label=='r' else np.where(w,3,2)][:,p]
        print(new._basis_rows(x[:,p]),result(x[:,p])[0])
        fit(design,tuple(np.array(['first','second','third','fourth'])[p]),z)
def rows():
    rng=np.random.default_rng(61)
    for offset in range(12):
        d=45/272*1e-9
        for _ in range(offset):d=np.nextafter(d,0.)
        x=np.array([[1,0,0,0],[1,d,0,0],[1,-d,0,0],[0,1,0,0],[0,0,1,1],[0,0,1,-1.]])
        def design(label,time,h):
            v,w=np.asarray(h['V'],int),np.asarray(h['W'],int)
            return x[np.where(w,3,v) if label=='r' else np.where(w,4+v,2)]
        ratio=272*D(float(d))/(45+838*D(float(d))**2+272*D(float(d))**2)
        if ratio>=D(1e-9):continue
        examples={}
        for i in range(50):
            z=data.iloc[rng.permutation(len(data))].reset_index(drop=True)
            a=np.stack([design(l,1,z) for l in ('r','never')],1).reshape(-1,4)
            examples.setdefault(result(a)[1][:,0].sum(),z)
            if len(examples)==2:
                print('rounded',offset,ratio,D(1e-9))
                for z in examples.values():fit(design,('first','second','third','fourth'),z)
                return
def units():
    for k in range(1,100):
        for d in (1e-9,np.nextafter(1e-9,0),np.nextafter(1e-9,1)):
            a=np.array([[1.,0],[0,k],[.5,.5*d*k]])
            bs=[a,a*[1e-6,1e6],a*[1e6,1e-6]]
            if len(set(tuple(result(b)[0]) for b in bs))>1:
                for b in bs:print('unit',b[1,1],2*D(float(b[2,1]))/D(float(b[1,1])),result(b)[0])
                return
columns()
rows()
units()
a=np.array([[1,0],[1,5e-10],[0,1.]])
print('slope',both(a,s=[1,1,0]))

