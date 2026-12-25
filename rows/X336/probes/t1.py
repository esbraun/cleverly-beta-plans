import sys; sys.path.insert(0,"/tmp/x336")
from pilot import *
from scipy.linalg import hadamard
import cleverly
print(cleverly.__file__)
def go(f,kw,model=None,**ex):
    d=model or (lambda a,V:np.column_stack([np.ones(len(V)),np.full(len(V),a),np.asarray(V["V"],float),a*np.asarray(V["V"],float)]))
    t=ex.pop("terms",("1","a","v","av"))
    o=dict(outcome_learner=GLM(),treatment_learner=GLM(family="binomial"),random_state=0,q_bounds=(-14.,14.),outcome_by_arm=True,n_folds=5)|ex
    return TMLE(msm=MSM(design=d,terms=t,design_kind="known"),estimands=["msm"],**o).fit(CausalData.from_frame(f,**(dict(outcome="Y",treatment="A",covariates=["W","V","X"],treatment_probabilities={1:"p1",0:"p0"},mechanism_law="target")|kw))).single()
def data(thin,kind,seed=3,G=80,where=None,order=None):
    rng=np.random.default_rng(seed); psu=np.repeat(np.arange(80),25); n=len(psu); v=np.zeros(n)
    hold=where if where is not None else rng.permutation(80)[:len(thin)]
    for g,c in zip(hold,thin): v[rng.choice(np.flatnonzero(psu==g),c,replace=False)]=1
    x,w=rng.uniform(-1,1,n),rng.normal(size=n); a=rng.binomial(1,.4,n); u=rng.normal(0,.5,80)[psu]
    y=.5*w+.3*x+.2*v+a*(.4+.5*v+.6*x+.5*w+u)+rng.normal(size=n)
    f=pd.DataFrame(dict(Y=y,A=a,V=v,X=x,W=w,p1=.4,p0=.6)); return attach(f,kind,psu,rng,np.ones(n))
def show(r,t):
    print("==",t)
    for k,e in r.estimates.items(): print(f"   {k:10s} psi {e.psi:7.3f} var {e.variance:.6f} {e.inference} ref={e.reference_df}")
if __name__=="__main__":
    import warnings; warnings.simplefilter("ignore")
    part=sys.argv[1]
    if part=="t1":
        f,des=data(SEVEN,"JK1"); A=go(f,dict(weights="wt",replicates=des),cross_fit=False); B=go(f,dict(id="psu"),cross_fit=False)
        for k in A.estimates: print(k,"JK1/cluster variance ratio",A[k].variance/B[k].variance,"80/79 =",80/79)
        print("same estimates",max(abs(A[k].psi-B[k].psi) for k in A.estimates))
    if part=="cells":
        # indicator-coded cells, thin level in 7 units of 7 different pairs
        ind=lambda a,V:np.column_stack([(1-a)*(1-np.asarray(V["V"],float)),a*(1-np.asarray(V["V"],float)),(1-a)*np.asarray(V["V"],float),a*np.asarray(V["V"],float)])
        for kind in ("JKn","BRR","JK1"):
            f,des=data(SEVEN,kind,where=[0,10,20,30,40,50,60]); show(go(f,dict(weights="wt",replicates=des),ind,terms=("c00","c10","c01","c11")),"indicator cells, 7 pairs "+kind)
        for kind in ("JKn",):
            f,des=data(SEVEN,kind,where=[0,10,20,30,40,50,60]); f.loc[(f.V==1)&(f.A==0),"A"]=1
            show(go(f,dict(weights="wt",replicates=des),ind,terms=("c00","c10","c01","c11")),"indicator cells, empty untreated at V=1 "+kind)
    if part=="refit":
        for K in (3,4,5,8):
            for kind in ("JK1","BRR"):
                f,des=data((12,)*K,kind); r=go(f,dict(weights="wt",replicates=des),replicate_variance="refit",cross_fit=False); show(r,f"refit {kind} K={K} units")
