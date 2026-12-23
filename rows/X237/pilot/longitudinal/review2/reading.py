"""Second reading of section 6: probability that the 99% interval of SE/SD ends below .98, at 20,000 replications (standard error 1/sqrt(2R))."""
import math
from scipy.stats import norm
s = 1/math.sqrt(40000)
for t in (.98, .975, .97, .965, .96, .95): print(t, round(norm.cdf((.98 - 2.576*s - t)/s), 3))
print("any of 31 cells flagged, all at .98:", round(1 - (1 - norm.cdf(-2.576))**31, 3))
print("P(no event) at a Poisson mean of 4:", round(math.exp(-4), 3))
