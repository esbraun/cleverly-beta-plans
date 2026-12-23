import json,numpy as np
from scipy.stats import beta,binom,norm
def p(R,c,L,U):
    k=np.arange(int((L-.01)*R),min(R,int((U+.01)*R)));lo=beta.ppf(.005,k,R-k+1);hi=beta.ppf(.995,k+1,R-k);ok=k[(lo>=L)&(hi<=U)];return binom.cdf(ok[-1],R,c)-binom.cdf(ok[0]-1,R,c)
c=[.9471,.9451,.9496,.9439,.95,.9507]   # pooled pilot, six rare targets
sr=[.9925,.9945,.998,.9915,1.009,1.011] # SE ratios: mean of the two runs in results.md
dc=[.955,.949,.947];ds=[1.014,.999,.999]
def s(R,m,sd=1.1): # SD of the ratio of rms SE to SD, generous sd/sqrt(R)
    se=sd/np.sqrt(R);q=2.5758;return norm.cdf((1.07-q*se-m)/se)-norm.cdf((.93+q*se-m)/se)
bands={6000:.941,10000:.998}
for R in (60000,70000):
    rare=np.prod([p(R,x,.94,.97) for x in c]);rs=np.prod([s(R,x) for x in sr]);d=np.prod([p(20000,x,.935,.965)*s(20000,y) for x,y in zip(dc,ds)])
    print(R,'rare cov',round(rare,3),'rare SE',round(rs,4),'dense',round(d,4),{f'all, bands at {b}':round(rare*rs*d*v,3) for b,v in bands.items()})
