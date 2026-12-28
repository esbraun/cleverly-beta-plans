"""Pass probability of each study gate at 4,000 fits, from the rates of pilot.txt and mediation.txt."""
import numpy as np
from scipy import stats
n=4000;k=np.arange(n+1)
lo=np.where(k>0,stats.beta.ppf(.005,np.maximum(k,1),n-k+1),0);hi=np.where(k<n,stats.beta.ppf(.995,k+1,np.maximum(n-k,1)),1)
floor=k[lo>=.92].min();ceil=k[hi<=.98].max();side=k[lo<=.04].max()
print("floor passes from %d (%.4f); [.92,.98] up to %d (%.5f); a side passes up to %d (%.5f)"%(floor,floor/n,ceil,ceil/n,side,side/n))
ge=lambda p,c:stats.binom.sf(c-1,n,p);le=lambda p,c:stats.binom.cdf(c,n,p)
#       coverage, below, above of the new rule; coverage of the declared control (None: no control on the floor)
C={"mediation_rare":(.978,.0005,.022,.744),"skewed":(.9803,.0112,.0085,.9118),"skewed_or":(.9780,.0110,.0110,.9085),"hidden_side":(.9925,.0003,.0073,.8507),"empty_side":(.9690,.0195,.0115,.7155),"shared_rare":(.9810,.0190,0.,.8847),"natural":(.9915,.0085,0.,.8858),"tilt":(.9770,.0168,.0063,None),"large":(.9485,.0290,.0225,None),"two_ways":(.9450,.0290,.0260,None),"regimens":(.9760,.0040,.0200,None)}
tot=1.
for c,(p,b,a,w) in C.items():
    g=[ge(p,floor)]
    if c in("large","two_ways"): g.append(le(p,ceil))
    g+=[le(b,side),le(a,side)];q=1-sum(1-x for x in g)
    if w is not None: f=1-ge(w,floor);q-=1-f;print(c,"gates %.4f"%(1-sum(1-x for x in g)),"control fails its floor %.4f"%f)
    else: print(c,"gates %.4f"%q)
    tot-=1-q
def paired(d,p,q,m):
    """Lower 99% end of a paired difference of miss rates over m, one rate nested in the other."""
    v=d-(p-q)**2;s=np.sqrt(v/n);return stats.norm.cdf((p-q-m)/s-stats.norm.ppf(.995))
for nm,p,q,m in(("tilt, below: today over new",.0665,.0168,.03),("tilt, below: reversed sign over new",.0450,.0168,.015)): x=paired(p-q,p,q,m);tot-=1-x;print(nm,"%.4f"%x)
print("all gates together at least %.3f"%tot)
