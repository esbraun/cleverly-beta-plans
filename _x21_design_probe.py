import numpy as np
from scipy.special import expit, logit
rng = np.random.default_rng(1)
N = 4_000_000
w1 = rng.uniform(-2, 2, N); w2 = rng.binomial(1, .5, N)
L = -w1 + 2*w1*w2
g1 = expit(L)
for a in (0, 1):
    g = g1 if a == 1 else 1 - g1
    Q = expit(0.2*a + L)
    psi = Q.mean()
    A = rng.binomial(1, g1); Ia = (A == a)
    Y = rng.binomial(1, expit(0.2*A + L))
    D = Ia*Y/g - psi
    Dg = (Q/g)*(Ia - g)  # Qr = Q on this law
    eif = Ia/g*(Y-Q) + Q - psi
    print(a, "psi", round(psi,5), "sd_iptw_knownG", D.std().round(4), "sd_targeted", (D-Dg).std().round(4), "sd_eif", eif.std().round(4), "sd_wrongsign", (D+Dg).std().round(4))
    for h_name, h in (("const", np.ones(N)), ("W1", w1)):
        # first-order bias of untargeted IPTW from logit perturbation delta*h: -E[Q (1-g) h]*delta for arm 1 ; for arm 0 perturbation enters 1-g
        s = 1 if a == 1 else -1
        print("   h", h_name, "dpsi/ddelta", round(float(-np.mean(Q*(1-g)*h*s)),4))
print("g range", g1.min(), g1.max())
