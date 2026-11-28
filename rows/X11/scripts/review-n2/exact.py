import numpy as np
from scipy.stats import binom, norm
R=4000; kmin=3869
for cov in (0.975,0.972,0.970):
    p=1-binom.cdf(kmin-1,R,cov); print("true one-sided coverage",cov,"row pass",round(p,5),"30-row family",round(p**30,4))
z=norm.ppf(.995); s=0.756/R**.5; se_row=2*norm.cdf((0.07-z*s)/s)-1
print("SE-ratio family (c=0.756)",round(se_row**30,4),"x exact family at .975",round(se_row**30*(1-binom.cdf(kmin-1,R,.975))**30,4))
# shift of exact-endpoint coverage by the nubar-nu gap at S1: S=sqrt(.3*.2/.8), sigma=sqrt(.2273), nu=sqrt(1.8842), gap 1.33%
S=np.sqrt(.3*.2/.8); sh=S*np.sqrt(.2273)*np.sqrt(1.8842)*0.0133; print("S=%.4f shift=%.5f shift/0.0149=%.3f cov=%.4f"%(S,sh,sh/0.0149,norm.cdf(1.959964+sh/0.0149)))
# necessity displacement at (0.5,0.5,1) in value SDs
S2=np.sqrt(.25/.5); sg=np.sqrt(.2273)
for name,a,b in (("difference_known/upper_scale",2.2113,1.8842),("difference_natural_course",1.8842,0.8842)):
    d=S2*sg*(np.sqrt(a)-np.sqrt(b)); print(name,"displacement %.4f = %.2f value SDs (0.0149)"%(d,d/0.0149))
