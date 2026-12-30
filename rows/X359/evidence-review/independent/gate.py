from scipy.stats import beta,binom,norm
import numpy as np
n=5600
x=np.arange(1,n)
a=x[(beta.ppf(.005,x,n-x+1)>.92)&(beta.ppf(.995,x+1,n-x)<.98)]
print(a[0],a[-1])
for r in [.986,.972,.979,.985,1.014]:
    s=r/np.sqrt(2*(n-1))
    p=2*norm.cdf(1.96*r)-1
    u=norm.cdf((1.07-r)/s-2.576)-norm.cdf((.93-r)/s+2.576)
    print(r,round(u*(binom.cdf(a[-1],n,p)-binom.cdf(a[0]-1,n,p)),5))
print((5600*.55+2400*.32+1000*(.7+1.88+5.65)+17600*.50+2400*.03+2400*.55+5600*.55)/3600)
