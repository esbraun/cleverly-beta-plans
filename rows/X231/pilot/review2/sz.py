import numpy as np
from scipy.stats import beta,binom,norm
from functools import lru_cache
@lru_cache(None)
def acc(R,L,U):
    k=np.arange(int((L-.01)*R),min(R,int((U+.01)*R)));lo=beta.ppf(.005,k,R-k+1);hi=beta.ppf(.995,k+1,R-k);ok=k[(lo>=L)&(hi<=U)];return ok[0],ok[-1]
def p(R,c,L=.94,U=.97):
    a,b=acc(R,L,U);return binom.cdf(b,R,c)-binom.cdf(a-1,R,c)
print('any-R false pass at true .94:',[round(p(R,.94),5) for R in (60000,120000,300000)])
def need(c,t):
    for R in range(60000,2000001,10000):
        if p(R,c)>=t: return R
for c in (.945,.944,.943,.942,.9415): print('one target at',c,'smallest R for .90',need(c,.9))
for N in (28000,23000): print('pilot n',N,'largest pooled value whose exact 99% upper end < .945',max(k/N for k in range(int(.93*N),int(.945*N)) if beta.ppf(.995,k+1,N-k)<.945))
print('dense R=20000:',{c:round(p(20000,c,.935,.965),4) for c in (.947,.949,.955)})
rng=np.random.default_rng(1)
# assurance after pilot 2 if pooled equals first-pilot values
n=[28000,28000,23100,23100,24000,24000];c=[.9471,.9451,.9496,.9439,.95,.9507]
for R in (60000,70000,90000):
    print(R,'plug-in',round(np.prod([p(R,x) for x in c]),3),'averaged over pilot-2 error',round(np.prod([p(R,rng.beta(m*x,m*(1-x),20000)).mean() for m,x in zip(n,c)]),3))
# bands: GLM projected at R=6000
cov=[.9535,.9498,.9579,.9631,.9560,.9548,.9541,.9590,.9544,.9551,.9527,.9546]
rat=[(1.022,.995,1.050),(1.004,.977,1.029),(1.028,1.,1.056),(1.015,.988,1.042),(1.010,.983,1.036),(1.002,.972,1.031),(1.018,.991,1.043),(1.019,.993,1.045),(1.007,.976,1.034),(.992,.966,1.020),(.999,.971,1.032),(.991,.964,1.020)]
Rn=[5072,5338,4849,4876,5117,5226,5341,5364,5176,5324,5135,5420]
for R in (6000,10000):
    pr=[];q=2.5758
    for (m,l,h),r0 in zip(rat,Rn):
        se=(h-l)/2/q*np.sqrt(r0/R);pr.append(norm.cdf((1.07-q*se-m)/se)-norm.cdf((.93+q*se-m)/se))
    pc=np.prod([p(R,x,.92,.98) for x in cov]);print('bands GLM R',R,'coverage joint',round(pc,4),'SE-ratio each',np.round(pr,3),'joint',round(np.prod(pr),3))
