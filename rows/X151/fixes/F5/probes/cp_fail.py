"""X151-F5 review R1: exact probability that a cell of true coverage p fails the 99% Clopper-Pearson
lower end 0.92 at R draws, and the smallest passing point coverage."""
from scipy.stats import beta, binom
def pfail(p,R,bar=0.92):
    # smallest k whose CP 99% lower >= bar
    k=next(k for k in range(R+1) if k>0 and beta.ppf(0.005,k,R-k+1)>=bar)
    return binom.cdf(k-1,R,p), k/R
for R in (500,1000,2000,4000):
    print(R, " ".join("p=%.3f:%.4f"%(p,pfail(p,R)[0]) for p in (0.935,0.940,0.944,0.945,0.95)), "min p-hat %.4f"%pfail(.95,R)[1])
