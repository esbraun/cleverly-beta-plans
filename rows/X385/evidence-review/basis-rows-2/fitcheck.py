from base import *
import runpy,warnings,itertools
from decimal import Decimal as D,getcontext
getcontext().prec=70
t=runpy.run_path('tmle/tests/unit/test_constant_level.py')
original=new._row_support
def check(rare,d,gap,opposite=False,balanced=False):
    data=t['panel']()
    if rare:data.loc[data.index>=80,'W']=0
    if balanced:
        data.loc[data.index[data.W==0][0],'W']=1
        data.loc[(data.W==1) & (data.A==1),'Y']=5.0
        data.loc[data.W==0,'V']=np.arange(554)%2
    x=np.array([[1,0,0,0],[1,d,0,0],[1,-d,0,0],[0,1,0,0],[0,0,1,1],[0,0,1,1-gap]])
    def design(label,time,h):
        v,w=np.asarray(h['V'],int),np.asarray(h['W'],int)
        if label=='r': return x[np.where(w,3,v+int(opposite))]
        return x[np.where(w,4+v,0 if opposite else 2)]
    a=np.stack([design(l,1,data) for l in ('r','never')],1).reshape(-1,4)
    v=[D(float(y)) for y in a[:,1]]
    cross=D(float(d))*(np.count_nonzero(a[:,1]==d)-np.count_nonzero(a[:,1]==-d))
    square=sum(y*y for y in v)
    ratio=abs(cross)/max(abs(D(float(b))*square-y*cross) for y,b in zip(v,a[:,0]))
    for mod in (old,new):
        g,l,u=mod._row_support(a[:,None,:],np.ones(len(a)),np.ones((len(a),1)),np.ones((len(a),1)))
        print(mod.__name__,l[a[:,1]==1,0,0].sum())
    noise=100*np.finfo(float).eps*np.linalg.cond(a)
    print('case',rare,d,gap,opposite,'noise',noise,'ratio',float(ratio),'gram',np.linalg.cond(a.T@a))
    want=ratio>D(max(1e-9,noise))
    w=np.ones(len(a))
    def parts(b):return original(b[:,None,:],w,w[:,None],w[:,None])
    if gap==2:
        rng=np.random.default_rng(41)
        g,l,u=parts(a)
        assert not u.any() and (l[a[:,1]==1,0,0]==want).all()
        def signature(g):
            ids={}
            return [ids.setdefault(i,len(ids)) for i in g.ravel()]
        key=signature(g)
        orders=[np.concatenate([np.flatnonzero((a==x[i]).all(1)) for i in order]) for order in itertools.permutations(range(6))]
        for p in orders+[rng.permutation(len(a)) for _ in range(200)]:
            h,k,f=parts(a[p])
            assert signature(h[p.argsort()])==key and (k==l[p]).all() and not f.any()
        print('920 pass')
    for correct in ([False] if gap==2 else [False,True]):
        def wrap(b,*args):
            g,l,u=original(b,*args)
            if correct:l[b[:,:,1]==1,0]=want
            print('read',l[:,0,0].sum(),u)
            return g,l,u
        new._row_support=wrap
        msm=t['MSM'](design=design,terms=('first','second','third','fourth'),design_kind='known',link='identity')
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            r=t['fit'](data,msm=msm)
        e=r.estimates['msm_regimen[first]']
        print(correct,e.psi,e.ci if e.supplies_inference else None,t['held'](r))
        new._row_support=original
for rare in (True,False):check(rare,7.5e-10,2)
check(True,2e-10,.0006)
check(True,3e-10,.0007,True)



check(True,3e-10,.0007,True,True)


