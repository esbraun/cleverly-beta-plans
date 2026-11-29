"""X2 plan rev 3 sizing (S1, S2). Run: /home/user/cleverly-tmle/.venv/bin/python size.py

G0: the 99% bootstrap interval of the SE ratio inside [0.93, 1.07]. Under a calibrated variance
at df nu the SE ratio centres at c4(nu); its SD is sqrt(((kurt-1)/4 + 1/(2 nu) + mc)/R), with
mc = 1/(2 R_boot) for a bootstrap arm (Monte Carlo term) and nu_eff = 1/(1/df + 1/(R_boot-1))
for that arm. Arms of one cell share the draws, so the family counts cells and takes each cell's
worst arm.
"""
import numpy as np
from scipy.special import gammaln
from scipy.stats import norm, binom, beta

def c4(nu): return np.sqrt(2/nu)*np.exp(gammaln((nu+1)/2)-gammaln(nu/2))

def p_pass(R, nu, kurt=3.5, mc=0.0):
    mu = c4(nu); sd = np.sqrt(((kurt-1)/4 + 1/(2*nu) + mc)/R); hw = 2.576*sd
    return norm.cdf((1.07-hw-mu)/sd) - norm.cdf((0.93+hw-mu)/sd)

RB = 200
def boot_nu(df): return 1/(1/df + 1/(RB-1))

# (cell, df, has bootstrap arm)
CELLS = [("A15",15,True),("A31",31,True),("A63",63,True),("A31m",31,False),
         ("B15",15,True),("B31",31,True),("B63",63,True),("S3",20,True),("U",30,True),("P",31,False)]

def cell_pass(R, df, boot, kurt):
    arms = [p_pass(R, df, kurt)]
    if boot: arms.append(p_pass(R, boot_nu(df), kurt, mc=1/(2*RB)))
    return min(arms)

for kurt in (3.5, 4.0):
    for R in (5200, 5600, 6000):
        ps = [cell_pass(R, df, b, kurt) for _, df, b in CELLS]
        print(f"kurt {kurt} R {R} family10 {np.prod(ps):.4f} min cell {min(ps):.4f}")

R = 5600
print("per cell at R=5600, kurt 3.5:", {n: round(cell_pass(R, d, b, 3.5), 4) for n, d, b in CELLS})
print("bootstrap nu_eff:", {d: round(boot_nu(d), 1) for d in (15, 20, 30, 31, 63)})
print("S2 (df31, 4 arms, no bootstrap) at R=5600:", round(p_pass(5600, 31), 4))

def g1(R, cov):
    ks = np.arange(R+1); pk = binom.pmf(ks, R, cov)
    low = beta.ppf(0.01, ks, R-ks+1); low[0] = 0
    return pk[low >= 0.90].sum()
print("G1 at R=5600, coverage 0.93:", round(g1(5600, 0.93), 6))

# paired controls: ratio of mean SEs on the same fits; SD of the log ratio about
# sqrt(1/(2 nu R)) * sqrt(2) (two noisy SEs), conservative.
def ctrl_upper(R, ratio, ceiling, nu=31):
    sd = ratio*np.sqrt(2/(2*nu*R)); return norm.cdf((ceiling-2.576*sd-ratio)/sd)
def ctrl_lower(R, ratio, floor, nu=31):
    sd = ratio*np.sqrt(2/(2*nu*R)); return norm.sf((floor+2.576*sd-ratio)/sd)
print("iid control (0.69 < 0.80):", round(ctrl_upper(5600, 0.69, 0.80), 6))
print("cluster witness (1.5 >= 1.05):", round(ctrl_lower(5600, 1.5, 1.05), 6))
print("p_not_recalibrated (1.6 > 1.20), SE ratio vs SD, unpaired:",
      round(norm.sf((1.20 + 2.576*0.02 - 1.6)/0.02), 6))

# Rev 3 (review N2): G1 counts withheld refits as misses, so an (R) arm whose refits withhold on a
# share s of draws has all-draw coverage about cov * (1 - s). The largest share at which G1 still
# passes with probability 0.95, at R = 5,600:
def g1_share(R, cov, share): return g1(R, cov*(1-share))
for cov in (0.95, 0.94, 0.93):
    ok = [s for s in np.arange(0, 0.06, 0.0025) if g1_share(5600, cov, s) >= 0.95]
    print(f"G1 at R=5600, coverage {cov}: passes (>=0.95) up to withheld share {max(ok):.4f};"
          f" at share 0.01: {g1_share(5600, cov, 0.01):.4f}")

# Rev 3 (review N4): S2 controls on the rev-3 law (checks/r3_s2law.py, oracle, L=31:
# IID/stratified 0.721, cluster/stratified 1.141), and pessimistic values for fitted nuisances.
for ratio in (0.721, 0.76):
    print(f"S2 iid control at {ratio} (< 0.80):", round(ctrl_upper(5600, ratio, 0.80), 6))
for ratio in (1.141, 1.10):
    print(f"S2 cluster witness at {ratio} (>= 1.05):", round(ctrl_lower(5600, ratio, 1.05), 6))
r_jk = np.sqrt(2*61/62)
print(f"S2 jkn_with_jk1_constants at {r_jk:.3f} (> 1.20):", round(ctrl_lower(5600, r_jk, 1.20), 6))
