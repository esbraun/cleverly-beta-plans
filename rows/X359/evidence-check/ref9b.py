"""Finding 9. (a) fixed.py's plain TMLE projection against the library's guard=() on current main, five draws a law, difference in SE. (b) study_law's one-pass cells, old against new reference."""
import sys,fixed as F,est as E,measure as M,ref9 as R9,numpy as np,warnings
from scipy.special import expit,logit
from sklearn.linear_model import LogisticRegression
from tests.studies import projection_methods_law as W
warnings.simplefilter("ignore")
if "a" in sys.argv[1:]:
  for n in (300,1000):
    for law in ("trial","strata","score","two","strong"):
        for out in ("binary","continuous"):
            w=[];ws=[]
            for s in range(5):
                f,_=M.draw(law,out,n,np.random.default_rng([s,n]));b,D=F.fits(*F.prep(f,law,out),"cubic",("tmle",))["tmle"]
                r=M.fit(f,out,law,guard=());e=list(r.estimates.values());p=np.array([x.psi for x in e]);se=np.array([x.plugin_std_error for x in e]);fl=r.fluctuations["effect_modification"].outcome_floor
                w.append(abs(p-b).max()/1 if False else (abs(p-b)/se).max());ws.append((D.std(0,ddof=1)/np.sqrt(n)/se).min())
            print(n,law,out,"largest gap, SE",f"{max(w):.1e}","| prototype SE over library SE",np.round(min(ws),4),"| floor",fl.edges if hasattr(fl,'edges') else fl,flush=True)
if "b" in sys.argv[1:]:
  for c,n,m in (("glm",4000,300),("slow",4000,300),("both",4000,150)):
    d=[];ab=0
    for s in range(m):
        f=W.sample(n,np.random.default_rng([31,s,n]));A,Y,w1,w2=[f[k].to_numpy(float) for k in("A","Y","W1","W2")]
        D=(lambda a:np.column_stack([a,w1,w2,a*w1])) if c=="both" else (lambda a:np.column_stack([a,w1]));mm=LogisticRegression(C=np.inf,max_iter=2000,tol=1e-8).fit(D(A),Y)
        q=[logit(mm.predict_proba(D(np.full(n,a)))[:,1]) for a in(0.,1.)];phi=np.column_stack([np.ones(n),w1]);X=np.column_stack([w1,w2]);g=LogisticRegression(C=np.inf,max_iter=2000,tol=1e-8).fit(X,A).predict_proba(X)[:,1]
        if c=="slow": g=expit(logit(g)+W.slow_offset(w1,w2,n))
        i={};b0,s0=E.one(A,Y,1.,phi,q,g,np.eye(2),"cubic",se=True,g_lo=.01);b1,s1=R9.new(A,Y,1.,phi,q,g,np.eye(2),"cubic",se=True,g_lo=.01,out=i);d.append(np.r_[abs(b0-b1)/s1,s1/s0-1]);ab+=i["atbound"]>0 or i["clip0"]>0
    d=np.array(d);print(c,n,"draws",m,"with a clipped row",ab,"| largest point change, SE",f"{d[:,:2].max():.1e}","| SE ratio change, largest",f"{abs(d[:,2:]).max():.1e}","mean",f"{d[:,2:].mean():.1e}",flush=True)
