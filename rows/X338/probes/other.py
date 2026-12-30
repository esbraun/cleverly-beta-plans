"""Additional regression cases. W,V integrated with Gaussian quadrature."""
from run import msm, ev, save, np
from cleverly.longitudinal import LTMLE, SDR, BlipProjection
from cleverly.msm import MSM
from cleverly.learners import GLM
from scipy.special import expit
from tests.studies import longitudinal_msm_properties as S
import sys

x,w=np.polynomial.hermite_e.hermegauss(48)
w=w/w.sum()
def panel(tag,b,a0,n=4000,omega=1,sl=0,des="lin",eng="l"):
    smooth=tag.startswith("G")
    blip=tag.startswith("B")
    if smooth:
        sys.argv=["x",".",des,str(b),str(a0),str(sl),str(n),"1"]
        src=(ev/"smooth.py").read_text().split("def one(s)")[0]
    else:
        sys.argv=["x",".","-",eng,str(b),str(a0),str(n),"1"]
        src=(ev/"loading.py").read_text().split("def rules")[0]
    env=dict(__name__="other")
    exec(src,env)
    env["OM"]=omega
    P=env["P"]
    def generate(s):
        d,_=env["law"](n,np.random.default_rng([338,9,s]))
        def fit(low):
            args=dict(g_bounds="auto" if low=="auto" else (low,1.),outcome_learner=GLM(),
                      treatment_learner=GLM(),pseudo_learner=GLM(),random_state=1,simultaneous=False,
                      n_folds=2 if blip else 1 if eng=="l" else 5)
            if blip:
                e=BlipProjection(features={1:["W"],2:["L2"]},**args)
            else:
                model=MSM(design=env["X"],terms=env["T"],design_kind="known") if smooth else env["M"]["dose" if tag.startswith("L") else "dummy"]
                e=(SDR if eng=="sdr" else LTMLE)(P,reference=None,msm=model,**args)
            return e.fit(d,outcome="Y",treatment=["A1","A2"],baseline=["V","W"] if smooth else ["W"],time_varying=[[],["L2"]])
        f=fit(b)
        z=fit(1e-6) if tag in ("G1","G2","G3","G4","G5","G6","rare","B1","B2") else None
        if blip:
            nf=f.node_fits[0]
            k=list(nf.estimates)[-1]
            out=msm(nf,b,{k[12:-1]:None},z.node_fits[0])
            est=list(f.values())[1]
            assert abs(est.psi-nf[k].psi)<1e-9
            v=out[k[12:-1]]
            v.update(psi=est.psi,lo=est.plugin_interval[0],hi=est.plugin_interval[1],se=est.plugin_std_error,label=est.support.label,status=est.inference)
            return {"W":v}
        return msm(f,b,T,z)
    def mu(a,t):
        p=expit(-.2+.6*x+.8*a)
        base=-.5+(.5 if smooth else .7)*x+.4*a+.5*t
        if smooth: base=base[None,:]+.3*x[:,None]
        y=(p*expit(base+.6)+(1-p)*expit(base))@w
        if not smooth: return y
        Z=env["basis"](x)
        return np.linalg.solve(Z.T@(w[:,None]*Z),Z.T@(w*y))
    y=[mu(*plan) for plan in P.values()]
    if smooth: T=dict(zip(["always:b0","always:b1"],y[1]-y[0]))
    elif tag.startswith("L"): T={"dose":np.polyfit([0,1,1,2],y,1,w=np.sqrt([1,1,1,omega]))[0]}
    else: T={k:v-y[0] for k,v in zip(P,y) if k!="never"}
    return generate

def g19(b,s):
    S.G_BOUNDS=(b,1.)
    f=S.fit(S.sample(S.law.PROBS,2000,1000+s))
    return msm(f,b,dict(zip(S.NAMES,S.coefficients(S.law.PROBS))))
if __name__=="__main__":
    cases=[("G1",.07,.4,4000,1,.8),("G2",.04,.4,4000,1,1.),("G3",.04,.4,16000,1,1.),
           ("G4",.05,.4,4000,1,1.2,"soft"),("G5",.03,0,4000,1,1.2,"soft"),("G6",.1,.8,4000,1,1.2),
           ("rare","auto",-2.2),("ordinary","auto",-.9),("mild",.05,-.9),("raised",.15,-.9),
           ("folds",.15,-.9,4000,1,0,"lin","cf"),("sdr",.15,-.9,4000,1,0,"lin","sdr"),
           ("B1",.25,-.9),("B2","auto",-.9),("fair",.25,0,16000)]
    for j,(b,om) in enumerate([(.04,1),(.04,.3),(.02,.12),(.04,.075),(.06,.05),(.04,.03),(.02,.024),(.1,.024)]):
        cases.append(("L"+str(j),b,-2.6 if j==6 else -2,8000 if j==6 else 4000,om))
    laws={a[0]:panel(*a) for a in cases}
    for s in range(120):
        for tag,func in laws.items():
            if s<24 or tag in ("G1","G2","rare","ordinary","L2","B1"):
                save(tag,s,func)
        if s<48:
            for b in (1e-8,.1,.2,.3):
                save("reg"+str(b),s,lambda s:g19(b,s))
