"""Pass probability of every gate of the study at 4,000 fits a cell. The rates come from the pilots, and their own error counts: a rate read from m
pilot fits is a draw from Beta(hits + 1/2, others + 1/2), and a paired or length gate adds the pilot's standard error to that of the study."""
import numpy as np
from scipy import stats
n=4000;k=np.arange(n+1)
lo=np.where(k>0,stats.beta.ppf(.005,np.maximum(k,1),n-k+1),0);hi=np.where(k<n,stats.beta.ppf(.995,k+1,np.maximum(n-k,1)),1)
floor=k[lo>=.92].min();ceil=k[hi<=.98].max();side=k[lo<=.04].max()
print("floor passes from %d (%.4f); [.92,.98] up to %d (%.5f); a side passes up to %d (%.5f)"%(floor,floor/n,ceil,ceil/n,side,side/n))
def le(p,m,c): x=round(p*m);return stats.betabinom.cdf(c,n,x+.5,m-x+.5)
def ge(p,m,c): return stats.betabinom.sf(c-1,n,round(p*m)+.5,m-round(p*m)+.5)
# read: pilot fits, coverage, misses below, misses above (withheld fits count as misses of coverage alone), then its floor controls by name and coverage
C={"mediation_rare ratio":(1500,.990,0.,.010,("today",.753)),"mediation_rare difference":(1500,.995,.005,.005),
 "skewed":(4000,.9815,.0100,.0085,("today",.9118)),"skewed_or":(4000,.9788,.0103,.0110,("today",.9085)),"hidden_side":(4000,.9925,.0003,.0073,("today",.8507)),
 "empty_side":(2000,.991,0.,.0050,("today",.7195)),"two_parts":(4000,.9975,0.,.0025,("today",.8638)),"shared_rare":(4000,.9810,.0190,0.,("no shared group",.8847)),
 "natural":(4000,.9697,.0061,0.,("today",.8657)),"tilt":(4000,.9860,.0085,.0055),"large":(4000,.9497,.0283,.0220),"two_ways":(4000,.9563,.0195,.0243),
 "regimens":(4000,.9778,.0065,.0158),"part_first":(12000,.9609,0.,.0391,("today",.8469),("early slopes swapped",.8596)),"early_event":(4000,.9695,0.,.0305,("today",.8730)),
 "shared_event":(4000,.9845,.0155,0.,("today",.8598),("no shared group",.9042)),"empty_shared":(4000,.9715,.0010,.0275),
 "two_stochastic":(4000,.9990,0.,.0010,("no factor on V",.8370)),"separable_ratio":(600,.977,.0183,0.,("today",.8417)),
 "incremental_rare direct":(1000,1.,0.,0.,("today",.903)),"incremental_rare indirect":(1000,.995,0.,.005),"incremental_rare total":(1000,.976,.003,.021),
 "paf_rare paf":(4000,.9677,.0077,.0245),"paf_rare par":(4000,.9705,.0047,.0248),"paf_hidden paf":(4000,.9995,.0005,0.,("today",.8608)),"paf_hidden par":(4000,.9995,.0005,0.,("today",.8620)),
 "paf_median paf":(1000,1.,0.,0.,("today",.878)),"paf_median par":(1000,1.,0.,0.,("today",.878)),
 "paf_missing paf":(2000,.9950,.0040,.0010,("today",.8790)),"paf_missing par":(2000,.9960,.0020,.0020,("today",.8810)),"paf_missing par, gamma -1":(2000,.9940,.0020,.0040,("today",.8850)),
 "paf_missing par, gamma 1":(2000,.9945,.0050,.0005,("today",.8765)),"paf_missing par, gamma 2":(2000,.9935,.0065,0.,("today",.8560)),
 "paf_missing_plain paf":(2000,.9520,.0305,.0175),"paf_missing_plain par":(2000,.9580,.0220,.0200),"paf_missing_plain par, gamma -1":(4000,.9565,.0213,.0223),
 "paf_missing_plain par, gamma 1":(4000,.9548,.0218,.0235),"paf_missing_plain par, gamma 2":(4000,.9525,.0223,.0253)}
tot=1.
for c,(m,p,b,a,*W) in C.items():
    g=[ge(p,m,floor),le(b,m,side),le(a,m,side)]
    if c in("large","two_ways"): g.append(le(p,m,ceil))
    q=1-sum(1-x for x in g);tot-=1-q;t=[]
    for nm,w in W: f=le(w,m,floor-1);tot-=1-f;t.append("%s fails its floor %.4f"%(nm,f))
    print(c,"gates %.4f"%q,*t,sep=" | ")
# tilt_few: the gates read the shown bounds only, about .788 of the fits, 1,577 of the pilot's 2,000
N,M=int(.788*n),1577;j=np.arange(N+1);f1=j[np.where(j>0,stats.beta.ppf(.005,np.maximum(j,1),N-j+1),0)>=.92].min();s1=j[np.where(j>0,stats.beta.ppf(.005,np.maximum(j,1),N-j+1),0)<=.04].max()
bb=lambda p,c:stats.betabinom.cdf(c,N,round(p*M)+.5,M-round(p*M)+.5)
g=1-bb(.977,f1-1)-(1-bb(.023,s1))-(1-bb(0.,s1));w=le(.906,2000,floor-1);tot-=2-g-w;print("tilt_few par, gamma 2, shown | gates %.4f | nothing withheld fails its floor %.4f"%(g,w))
def paired(p,q,m,mar):
    """The new rule's misses are a part of the control's, so the difference is a rate."""
    d=p-q;s=np.sqrt(d*(1-d));return stats.norm.cdf((d-mar-stats.norm.ppf(.995)*s/np.sqrt(n))/(s*np.sqrt(1/n+1/m)))
for nm,p,q,m,mar in(("tilt, below: today",.0668,.0085,4000,.03),("tilt, below: reversed sign",.0372,.0085,4000,.01),("paf_rare, paf, above: today",.0630,.0245,4000,.02),
  ("paf_rare, par, above: today",.0650,.0248,4000,.02),("empty_shared, below: follow-up reading only",.0300,.0010,4000,.01),
  ("paf_missing, paf, above: the full rev 9 record",.0325,.0010,2000,.01),("paf_missing, par, above: the full rev 9 record",.0325,.0020,2000,.01),("paf_missing, par, gamma 2, above: nothing added",.0645,0.,2000,.03)):
    x=paired(p,q,m,mar);tot-=1-x;print("paired, "+nm,"%.4f"%x)
def length(mean,sd,m,a,b): s=sd*np.sqrt(1/n+1/m);return stats.norm.cdf((b-mean)/s)-stats.norm.cdf((a-mean)/s)
for nm,*x in(("hidden_side, over nothing added in [1.34, 1.51]",1.426,1.151,4000,1.34,1.51),("large, over today at most 1.03",1.004,0.001,1000,0,1.03),("two_ways, over today at most 1.05",1.026,.016,4000,0,1.05)):
    y=length(*x);tot-=1-y;print("length, "+nm,"%.4f"%y)
print("all gates and controls together: %.3f, a forecast from the pilots"%tot)
