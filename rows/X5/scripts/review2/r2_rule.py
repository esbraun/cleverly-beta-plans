from scipy.stats import norm; import numpy as np
z=norm.ppf(.995); r=np.sqrt(1000)
disc=lambda g: norm.cdf(r*(abs(g)-.25)-z)            # harness bias_discriminated (repeated_sizing.py:198)
noteq=lambda g: 1-(norm.cdf(r*(.25-g)-z)-norm.cdf(r*(-.25-g)+z))  # plan 5.1: not equivalent
for g in (0.236,0.27,0.277,0.299,0.305,0.349,0.40,0.429):
    print(f"bias {g:.3f}: P(not equivalent) {noteq(g):.4f}   P(discriminated) {disc(g):.4f}")
print("discriminated threshold for P>=0.90:", round(.25+(z+norm.ppf(.90))/r,3), " P>=0.999:", round(.25+(z+norm.ppf(.999))/r,3))
