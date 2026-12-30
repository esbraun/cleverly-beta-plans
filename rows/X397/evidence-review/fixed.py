import sys
sys.path.insert(0,"plans/rows/X397/probes")
from lib import fit,np,pd,MSM,DummyClassifier
if len(sys.argv)>1: import adjust
for scale in (1,.1):
    def design(a,d):
        return scale*np.column_stack([np.ones(len(d["x"])),np.broadcast_to(a,len(d["x"]))])
    model=MSM(design=design,terms=("i","a"),link="identity",design_kind="known")
    count=np.zeros(3,int)
    for j in range(20):
        r=np.random.default_rng(1994+j)
        a=np.arange(40)%2
        z=pd.DataFrame(dict(y=1.*(r.random(40)<.3+.4*a),a=a,x=np.arange(40),w=1.))
        e=list(fit(z,np.arange(40)//2,msm=model,fluctuation="linear",
                   outcome_learner=DummyClassifier(),q_bounds=None).estimates.values())[1]
        c=e.deciding[0]
        count+=np.array([e.supplies_inference,e.supplies_inference and e.ci[0]<=.4/scale<=e.ci[1],
                         c.design.unestimable_shares(c.coefficients)[0]>.01],int)
    print(scale,count,flush=True)
