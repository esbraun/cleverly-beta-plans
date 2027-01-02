from check import TMLE, ix, lr, h, np, pd, patch, warnings, replace, time
from cleverly.sensitivity import _tilt_targeting as t
from cleverly.sensitivity.missingness import _tilt_targets
from scipy.special import expit, logit

def one(i):
    rng = np.random.default_rng([433928672,1,i,53,16])
    w = rng.binomial(1,.012,2000)
    a = rng.binomial(1,.5,2000)
    cell = (w*a)==1
    r = rng.binomial(1,np.where(cell,.02,.9))
    y = rng.binomial(1,np.where(cell,.9,.05))
    d = pd.DataFrame(dict(A=a,W=w,Y=np.where(r,y,np.nan),R=r))
    f = TMLE(outcome_learner=ix(),treatment_learner=lr(),missingness_learner=ix(),
             cross_fit=True,n_folds=5,simultaneous=False,random_state=71,
             estimands=("par","paf")).fit(d,delta="R",outcome="Y",treatment="A",
                                         covariates=["W"]).single()
    for g in (-1.,2.):
        with patch.object(t,"arm_mean_curves",wraps=t.arm_mean_curves) as u, \
             patch.object(t,"natural_course_curve",wraps=t.natural_course_curve) as v, \
             patch.object(h,"observed_variance",wraps=h.observed_variance) as calls:
            vals,_ = t.targeted_tilt_estimates(f,f.repeats[0],list(_tilt_targets(f).values()),
                                               g,{0:1.,1:1.})
        x = vals["paf"]
        arm,nat,alpha,slopes = calls.call_args.args
        b,c = u.call_args.args,v.call_args.args
        B,I = t.arm_mean_curves(*b)
        O,N = t.natural_course_curve(*c)
        assert abs(x.psi-(1-B[0]/O))<1e-12
        def surface(args,ix):
            s=args[0]
            return t.tilted_regression(s.outcome,s.mechanism,np.array([g,g]))[ix],s.mechanism[ix]
        F,P = surface(b,(slice(None),0))
        D,Q = surface(c,(np.arange(len(a)),a))
        def inputs(arm,nat,ratio,j):
            return arm.chances[0][:,j],(a==j).astype(float),F,D,P,Q,g
        noise=h._cluster_noise(np.zeros_like(a),np.arange(len(a)),I[:,0]/len(a),
                               N/len(a),1,h.reference_quantile(alpha))
        func=h._ratio_reach
        def ci(opt):
            with patch.object(h,"_ratio_inputs",inputs), patch.object(
                h,"_ratio_reach",lambda *args:func(*args,noise=opt)):
                z=h.observed_variance(arm,nat,alpha,slopes,ratio=((len(a),B[0],O,F,D),))[0]
            return replace(x,_contrast=replace(x._contrast,bound=z,exact=0.)).ci
        def M(q,p):
            return p*q+(1-p)*expit(logit(q)+g)
        base=M(.05,.9)
        truth=1-base/(.994*base+.006*M(.9,.02))
        intervals=[ci(None),ci(noise)]
        yield [g,r[cell].sum(),*[int(l<=truth<=h1) for l,h1 in intervals],
               *[h1-l for l,h1 in intervals]]

warnings.simplefilter("ignore")
start=time.process_time()
d=pd.DataFrame([row for i in range(140) for row in one(i)],columns="g m old new w v".split())
for g,s in d.groupby("g"):
    for x in (s,s[s.m==0],s[s.m>0]):
        print(g,len(x),x.old.sum(),x.new.sum(),x.w.median(),x.v.median(),sum(x.v>x.w))
print(time.process_time()-start)
