import numpy as np
from scipy.stats import beta,binom
def P(p,R,L,U,a=.01):
    h=np.arange(R+1);lo=np.nan_to_num(beta.ppf(a/2,h,R-h+1));hi=np.nan_to_num(beta.ppf(1-a/2,h+1,R-h),nan=1.)
    ok=np.flatnonzero((lo>=L)&(hi<=U))
    return 0. if not len(ok) else binom.cdf(ok.max(),R,p)-binom.cdf(ok.min()-1,R,p)
for R in (30000,50000,60000,80000):
    for L in (.94,.935):
        print(R,L,'corrected',{p:round(P(p,R,L,.97),4) for p in (.944,.945,.946,.947)},'uncorrected',{p:float(f'{P(p,R,L,.97):.1e}') for p in (.932,.9335,.9345,.9355)})
print('plan sizes at .947 (six rare targets)',P(.947,30000,.94,.97)**6,'pilot pooled',P(.9471,30000,.94,.97)*P(.9451,30000,.94,.97)*P(.9496,30000,.94,.97)*P(.9439,30000,.94,.97)*P(.9500,30000,.94,.97)*P(.9507,30000,.94,.97))
for R in (2400,5250):
    print('bands R',R,{p:round(P(p,R,.92,.98),4) for p in (.95,.955,.96,.963)})
# SE ratio gate, spline r04 n=500: projected rms ratio .952, bootstrap sd at 5176 rows
sd=(.978-.929)/(2*2.576)
from scipy.stats import norm
for R in (2400,5250,20000,30000):
    s=sd*np.sqrt(5176/R);print('SE gate r04 spline n500 R',R,'sd',round(s,4),'pass',round(norm.cdf((.952-2.576*s-.93)/s),3))
c4=np.sqrt(2/5)*np.exp(__import__('scipy.special',fromlist=['gammaln']).gammaln(3)-__import__('scipy.special',fromlist=['gammaln']).gammaln(2.5))
print('sqrt(5/6)',np.sqrt(5/6),'mean root chi2_5',c4,'product',np.sqrt(5/6)*c4)
print('P(K>=6)',binom.sf(5,2000,.0005141505829491666))
print('fits',30000*3+30000/.3897,'rare1 return share',3118/8000,'CPU-h',(30000*3+30000/.3897)/3.5/3600)
