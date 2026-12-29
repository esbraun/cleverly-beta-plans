from scipy.stats import binom as b, norm
import numpy as np
for n in [2000,3400,3500,5700]:
    k=int(b.ppf(.995,n,.92))+1
    print(n,k,np.round(b.sf(k-1,n,[.94,.95]),6))
n=4000
print("half count",round(b.sf(1999,n,.57),8))
p=[.955,.955,.957,.951,.964,.955,.964,.960,.960]
gate=lambda q:b.cdf(3895,n,q)-b.cdf(3723,n,q)
print("ceiling",b.ppf(.005,n,.98))
print("joint upper",round(np.prod([gate(q) for q in p]),6))
for q in [.96,.965,.97,.975]:
    print(q,round(gate(q),6))
for n,q in [(15600,.970),(2400,.947),(2400,.950)]:
    k=int(b.ppf(.995,n,.92))+1
    print(n,q,k,round(b.sf(k-1,n,q),6))
for x in [.965,.953,1.074]:
    sd=x/(2*15599)**.5
    print(x,round(norm.cdf((1.07-x)/sd-2.576)-norm.cdf((.93-x)/sd+2.576),6))
