import sys; sys.path.insert(0,"/tmp/x336")
exec(open("/tmp/x336/r3.py").read().split("for k in (0,1,500)")[0])
def frame2(seed,held):
    f=frame(seed,k=0); rng=np.random.default_rng(seed)
    f["S"]=(f.psu<held).astype(float); f["A"]=rng.binomial(1,.5,len(f)); f["Y"]=rng.binomial(1,expit(-.5+.5*f.W+f.A*(.3+.6*f.S))); return f
def m2(f,rep,**ex):
    kw=dict(weights="wt",replicates=JK) if rep else dict(id="psu")
    return TMLE(msm=MSM(design=d,terms=("1","a","s","as"),design_kind="known"),estimands=["msm"],**(G|ex)).fit(CausalData.from_frame(f,outcome="Y",treatment="A",covariates=["W","S"],**kw)).single()
import cleverly; print(cleverly.__file__)
for h in (1,2,3,4,8):
    f=frame2(3,h)
    for t,fn in (("cluster",lambda:m2(f,0)),("rep lin",lambda:m2(f,1)),("rep refit",lambda:m2(f,1,replicate_variance="refit")),("jack",lambda:m2(f,0,cluster_variance="jackknife",cross_fit=True))):
        try: r=fn()
        except Exception as x: print(h,t,type(x).__name__,str(x)[:150]); continue
        x=r.estimates["msm[as]"]; y=r.estimates["msm[a]"]
        rec=x.replicate if x.replicate is not None else x.jackknife
        fails=getattr(rec,"failures",None)
        print(f"held={h} {t:10s} as: se={np.sqrt(x.variance):.3f} {x.inference} df={x.reference_df} | a: {y.inference} df={y.reference_df} fails={str(fails)[:170]}")
