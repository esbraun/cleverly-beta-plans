"""Plan rev 8, 5.1: the coverage leg of the declared two-stage calibration screen (design reviews
static-3 to static-5), for one row at true coverage p and an SE ratio of 1.  Stage 1 reads 4,000
draws: |c - 0.95| beyond 3.56 binomial SD (0.0123) is confirmed, between 2.576 SD (0.0089) and that
is sent to the follow-up; the follow-up pools 16,000 draws and confirms beyond 3.56 SD at 16,000
(0.0062), and clears otherwise.  Prints P(confirmed), P(follow-up) and P(cleared) per p, exactly
(normal approximation; the stage-2 draws are independent of stage 1).
Usage: coverage_screen8.py"""
import numpy as np
from scipy.stats import norm
sd = lambda p, n: np.sqrt(p * (1 - p) / n)
s4, s16 = sd(0.95, 4000), sd(0.95, 16000)
lo1, hi1, hi2 = 2.576 * s4, 3.56 * s4, 3.56 * s16
x, wq = np.polynomial.hermite_e.hermegauss(200); wq = wq / wq.sum()
for p in (0.95, 0.947, 0.945, 0.94, 0.935, 0.93):
    c1 = p + sd(p, 4000) * x
    conf1 = np.abs(c1 - 0.95) > hi1
    zone = (np.abs(c1 - 0.95) > lo1) & ~conf1
    # stage 2: pooled = (4000 c1 + 12000 c2) / 16000, c2 ~ N(p, sd(p, 12000))
    m = (4000 * c1 + 12000 * p) / 16000; s = 12000 * sd(p, 12000) / 16000
    conf2 = norm.cdf((0.95 - hi2 - m) / s) + norm.sf((0.95 + hi2 - m) / s)
    pc = np.sum(wq * (conf1 + zone * conf2)); pf = np.sum(wq * zone)
    print(f"true coverage {p:.3f}: confirmed {pc:.3f}, follow-up owed {pf:.3f}, cleared {1 - pc:.3f}")
