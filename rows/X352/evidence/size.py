"""Pass probability of each study gate at 4,000 fits, from the rates of pilot.txt, mediation.txt, nodes.txt and paf.txt."""
import numpy as np
from scipy import stats
n=4000;k=np.arange(n+1)
lo=np.where(k>0,stats.beta.ppf(.005,np.maximum(k,1),n-k+1),0);hi=np.where(k<n,stats.beta.ppf(.995,k+1,np.maximum(n-k,1)),1)
floor=k[lo>=.92].min();ceil=k[hi<=.98].max();side=k[lo<=.04].max()
print("floor passes from %d (%.4f); [.92,.98] up to %d (%.5f); a side passes up to %d (%.5f)"%(floor,floor/n,ceil,ceil/n,side,side/n))
ge=lambda p,c:stats.binom.sf(c-1,n,p);le=lambda p,c:stats.binom.cdf(c,n,p)
#       coverage, below, above of the new rule; coverage of the declared control (None: no control on the floor)
C={"mediation_rare":(.990,0.,.010,.753),"skewed":(.9815,.0100,.0085,.9118),"skewed_or":(.9788,.0103,.0110,.9085),"hidden_side":(.9925,.0003,.0073,.8507),"empty_side":(.9750,.0180,.0070,.7155),"two_parts":(.9968,0.,.0032,.8638),"shared_rare":(.9810,.0190,0.,.8847),"natural":(.9697,.0061,0.,.8657),"tilt":(.9860,.0085,.0055,None),"large":(.9497,.0283,.0220,None),"two_ways":(.9555,.0198,.0248,None),"regimens":(.9868,.0027,.0105,None),"part_first":(.9652,0.,.0348,.8710),"early_event":(.9768,0.,.0232,.8830),"two_stochastic":(.9990,0.,.0010,.8255),"shared_event":(.9820,.0180,0.,.8953),"incremental_rare":(.9995,0.,.0005,.9030),"paf_rare":(.9698,.0097,.0205,None)}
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
for nm,p,q,m in(("tilt, below: today over new",.0668,.0085,.03),("tilt, below: reversed sign over new",.0372,.0085,.015),("paf_rare, paf, above: today over new",.0597,.0205,.02),("paf_rare, par, above: today over new",.0573,.0205,.02)): x=paired(p-q,p,q,m);tot-=1-x;print(nm,"%.4f"%x)
x=1-2*stats.norm.sf(.084/(1.151/np.sqrt(n)));tot-=1-x;print("hidden_side, length over nothing added in 1.426 +- .084: %.4f"%x)
print("all gates together at least %.3f"%tot)
