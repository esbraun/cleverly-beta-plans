# review 5: pass probability of P0-h's fallback gate (R=2000, one-sided 99% CP upper <= 0.075)
from scipy.stats import beta, binom
R=2000; k=max(k for k in range(R) if beta.ppf(0.99,k+1,R-k)<=0.075)
print("largest passing k",k)
for p in (0.05,0.054,0.057,0.06,0.065): print(p, round(binom.cdf(k,R,p),4))
print("joint at 0.054,0.057:", round(binom.cdf(k,R,0.054)*binom.cdf(k,R,0.057),4))
for R in (3200,5000):
    k=max(k for k in range(R) if beta.ppf(0.99,k+1,R-k)<=0.075)
    print(R, k, [round(binom.cdf(k,R,p),4) for p in (0.054,0.057,0.06)])
