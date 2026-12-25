from scipy.stats import beta,binom
def allow(R,c):
    k=0
    while beta.ppf(.99,k+1,R-k)<=c:k+=1
    return k-1
for nm,R,c,rs in(('L1',8000,.01875,(.0125,.009)),('L2',8000,.00375,(.0025,.0016,.0012)),('L2',16000,.00375,(.0025,.0016,.0012)),('L9',8000,.0075,(.005,.003)),('L9',16000,.0075,(.005,.003)),('L2 40k',40000,.00375,(.0025,)),('L2 30k',30000,.00375,(.0025,)),('L9 24k',24000,.0075,(.005,)),('L5',8000,.05,(.025,)),('comb 8000 vs .0125',8000,.05,(.0125,))):
    k=allow(R,c);print(nm,R,c,'max',k,[(r,round(binom.cdf(k,R,r),4)) for r in rs], 'reject prob at 2x nominal',round(1-binom.cdf(k,R,2*rs[0]),4))
