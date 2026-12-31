from trial import *
from tests.unit import test_msm_node_tiles as mt

def tiled(m,s):
    def design(a,frame):
        w=np.asarray(frame["W1"])
        return np.column_stack([np.ones_like(w),np.broadcast_to(a,w.shape),m+s*w])
    spec=MSM(doses=(-1.,1.),design=design,design_kind='known',terms=('1','a','w'))
    x=TMLE(msm=spec,outcome_learner=mt.LinearRegression(),treatment_learner=mt.LogisticRegression(max_iter=1000),
        q_bounds=(-30.,30.),random_state=0,cross_fit=False,simultaneous=False).fit(mt._frame(700),outcome='Y',treatment='A',
        treatment_kind='continuous',covariates=['W0','W1','W2']).single()
    e=list(x.estimates.values())[-1]
    return np.r_[e.psi,e.ci,e.influence_curve]*s

def limits():
    z,v=np.random.default_rng(388).normal(size=(2,1200))
    for label,y in [('copy',2*z),('near',2*z+1e-7*v),('round',np.round(2*z,6)),('ok',2*z+.001*v),('zero',0*z),('constant',0*z+310)]:
        errors=[]
        for u in 10.**np.arange(-12,13):
            x=np.column_stack([np.ones_like(z),z,u*y])
            try: gate(x.T@x,['1','z','y'])
            except DataError as e: errors.append(str(e))
        print(label,len(errors),set(errors))
    for m in [49999.,50001.]:
        x=np.column_stack([np.ones_like(z),m+np.tile([-1.,1.],600)])
        try: print(m,gate(x.T@x,['1','z']))
        except DataError: print(m,'refused')
if __name__=='__main__':
    start=process_time()
    limits()
    warnings.simplefilter('ignore')
    mt.node_arms.TILE_BYTES=2**17
    ref=tiled(0,1)
    enable()
    for m,s in [(0,1),cases['K'],cases['birth'],cases['year'],(0,1e-12),(0,1e12)]:
        a=tiled(m,s)
        print(m,s,a[:3],max(abs(a[:3]-ref[:3])),max(abs(a-ref)),a.tobytes()==ref.tobytes(),flush=True)
    print('CPU',process_time()-start)
