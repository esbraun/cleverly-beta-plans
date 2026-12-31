from trial import *
from tests.unit import test_longitudinal_msm as l, test_hazard_msm as h, test_blip_projection_exact as b
from tests.unit import test_projection_fold_rank as t
from cleverly.estimators.serialize import dumps,loads
from sklearn.linear_model import LinearRegression
import traceback
read=bl._read_node
phi0=bl._phi

def node(node,data,rows,fit,phi,weight,kappa,prefix=None,**kw):
    w=data.weights[rows]*weight
    r=transform(phi,w)
    if r is None:
        return read(node,data,rows,fit,phi,weight,kappa,prefix,**kw)
    z=normalized(phi,r)
    # Plain node in QR coordinates. For prefix preserve every stage target,
    # scale the already estimated equations (intercept and one binary feature).
    if prefix is not None:
        values=bl._slot_values(node,fit)
        stage=prefix(bl._targets(node,phi,weight,[v.raw for v in values]),
            bl._targets(node,phi,weight,[v.untargeted for v in values])[None])
        p=node.p
        g=bl._unvech(stage.means[None,p:],p)[0]
        gate(g,node.features)
        u=np.linalg.inv(r)
        def tr(x):
            return np.hstack([x[:,:p]@u,bl._vech(u.T@bl._unvech(x[:,p:],p)@u)])
        prefix=lambda *_:replace(stage,means=tr(stage.means[None])[0],curve=tr(stage.curve))
    a=read(node,data,rows,fit,z,weight,kappa,prefix,**kw)
    return replace(a,beta=np.linalg.solve(r,a.beta),alpha=np.linalg.solve(r,a.alpha),
        curve=np.linalg.solve(r,a.curve.T).T,gram=r.T@a.gram@r)

def route(kind,m,s):
    def code(x):
        x=x.copy()
        x[:,1]=m+s*x[:,1]
        return x
    if kind.startswith('blip'):
        bl._phi=lambda *a:code(phi0(*a))
        law=b.laws.law_q() if kind.endswith('Q') else b.laws.law_p()
        j=3 if kind.endswith('Q') else 1
        law=replace(law,features={j:law.features[j]})
        result=b.fit(law)
        return b.reported(result,j),b.curves(result,j)
    if kind=='long':
        model=MSM(design=lambda *a:code(l.dose_design(*a)),terms=('1','t'),design_kind='known')
        result=l.fitted_regimens(msm=model)
    else:
        model=MSM(design=lambda *a:code(h._design(False)(*a)),terms=('1','a','t'),design_kind='known',link='logit')
        result=h._fit(h.LAW,model)
    a=result.msm_fits[0]
    return a.beta,a.influence_curves

def stress():
    for kind in ['long','hazard','blipP','blipQ']:
        for m,s in [(0,1),cases['K'],cases['birth'],cases['year'],(0,1e-12),(0,1e12)]:
            try:
                beta,ic=route(kind,m,s)
                if (m,s)==(0,1): ref,curve=beta,ic
                T=np.eye(len(beta))
                T[0,1]=m
                T[1,1]=s
                print(kind,m,s,ref,np.max(abs(T@beta-ref)),np.max(abs(ic@T.T-curve)),flush=True)
            except Exception as e:
                print(kind,m,s,type(e).__name__,str(e)[:155],traceback.extract_tb(e.__traceback__)[-1].name,flush=True)
if __name__=='__main__':
    warnings.simplefilter('ignore')
    start=process_time()
    enable()
    bl._read_node=node
    stress()
    print('CPU',process_time()-start)
