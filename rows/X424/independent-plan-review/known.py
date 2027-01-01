"""X424 rev 3 for AdaptiveIPTW with known treatment probabilities, complete outcomes."""
import os, sys; sys.argv=["x","onestep","extrap","0"]+sys.argv[1:]
__file__ = os.path.abspath(__file__)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ordinary.py")).read().split("for nm in sys.argv")[0])
warnings.simplefilter("ignore")
def go(form,i):
    rng=np.random.default_rng([424,77,i]); w=rng.binomial(1,.4,2000); g=np.where(w==1,.997,.35); a=rng.binomial(1,g)
    q=np.array([[.02,.06],[.06,.05]]); y=rng.binomial(1,q[a,w]); p=np.array([.6,.4])
    o=((q[1]*[.35,.997]+q[0]*[.65,.003])@p); tr=1-(q[0]@p)/o
    d=pd.DataFrame(dict(A=a,Y=y.astype(float),W=w,g1=g,g0=1-g))
    with x.candidate():
        f=AdaptiveIPTW(form=form,g_bounds=(.001,.999),cross_fit=False,outcome_learner=LR(),simultaneous=False,random_state=1,estimands=("par","paf")).fit(d,outcome="Y",treatment="A",covariates=["W"],treatment_probabilities={0:"g0",1:"g1"}).single()
        e=f["paf"]; r=[int(((a==0)&(w==1)).sum())]
        for b in (x.log[-1][0],x.log[-1][2]):
            lo,hi=replace(e,_contrast=replace(e._contrast,bound=b)).ci; r+=[lo<=tr<=hi,hi-lo]
    return r
for form in ("one_step","targeted"):
    R=[]; bad=0
    for i in range(150):
        try: R.append(go(form,i))
        except Exception as q: bad+=1; why=type(q).__name__
    print(form,"no estimate or interval",bad,why if bad else "")
    d=pd.DataFrame(R,columns=["m","main","Lmain","new","Lnew"]); z=d[d.m==0]
    print(form,d.main.sum(),d.new.sum(),len(d),"empty",z.main.sum(),z.new.sum(),len(z),"lengths",d.Lmain.median().round(3),d.Lnew.median().round(3))
