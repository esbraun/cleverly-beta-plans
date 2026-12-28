"""X356: equation (9) round by round for two fits whose mechanism differs by 1e-12 on the logit (guard Q, linear reduced learners).
sv: singular values of its unit-norm covariate; eps: its coefficients. python trace.py both 1"""
import os,sys;os.environ.setdefault("RANK","1e-10,0")
import jitter as J,numpy as np,warnings,cleverly.fluctuation.mechanism as M,cleverly.estimators.targeting as T
warnings.simplefilter("ignore");log=[]
o=T._solve_reduced_mechanism
def w(response,propensity,reduced,weights,arms,**k):
    r=o(response,propensity,reduced,weights,arms,**k)
    h=T.reduced_mechanism_covariate(reduced,propensity,bounds=k["bounds"]);d=np.sqrt((h**2).mean(0));sv=np.linalg.svd(h/d/np.sqrt(len(h)),compute_uv=False)
    log.append(dict(gin=np.array(propensity),qr=reduced.qr.copy(),h=h,sv=sv,g=np.array(r.targeted if hasattr(r,"targeted") else r.propensity),eps=np.array(r.epsilon),conv=r.converged,fail=getattr(r,"failure",None)));return r
T._solve_reduced_mechanism=w
law,seed=sys.argv[1],int(sys.argv[2])
R=[]
for e,d in((0.,0),(1e-12,1)):
    log.clear();x=J.go(("slope","linear",law,seed,("Q",),e,d));R.append((x[1],list(log)))
print(R[0][0],R[1][0],len(R[0][1]),len(R[1][1]))
D=lambda a,b:float(abs(a-b).max())
for i,(a,b) in enumerate(zip(R[0][1],R[1][1])): print(i,"gin %.1e qr %.1e gout %.1e"%(D(a["gin"],b["gin"]),D(a["qr"],b["qr"]),D(a["g"],b["g"])),"sv",np.array2string(a["sv"],precision=1),"eps",np.array2string(a["eps"],precision=2),np.array2string(b["eps"],precision=2),a["conv"],b["conv"],a["fail"],b["fail"],"g range %.3g %.3g moved %.2g"%(a["g"].min(),a["g"].max(),D(a["g"],a["gin"])))
