import sys, numpy as np
from scipy.stats import norm, t as tdist
from balpilot import gen, moments
mode, reps, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
g1 = (1 - 5**0.5)/2; g2 = (1 + 5**0.5)/2; pm = (5**0.5 + 1)/(2*5**0.5)
cnt = dict(bonf_t=0, boot_gauss=0, boot_mammen_stud=0, boot_rad_stud=0)
for s in range(reps):
    r = np.random.default_rng(70000 + s)
    clustered = mode == "C"
    X, A, mu, v, cl = gen(n, clustered, r)
    ratio = np.exp(0.5*(A - mu)/v - 0.125/v)
    phi = moments(ratio, A, A + 0.5, X, [0, 0, 0, 0, 1] + ([0] if clustered else []))
    nn, m = phi.shape; c = phi - phi.mean(0)
    if clustered:
        G = cl.max() + 1; u = np.zeros((G, m)); np.add.at(u, cl, c)
    else:
        u = c
    k = u.shape[0]; se = np.sqrt((u**2).sum(0)*k/(k - 1))/nn
    z = np.abs(phi.mean(0)/se); zmax = z.max()
    cnt["bonf_t"] += zmax > tdist.ppf(1 - 0.025/m, k - 1)
    B = 999
    xi = r.standard_normal((B, k))
    cnt["boot_gauss"] += (1 + np.sum(np.abs(xi @ u/nn/se).max(1) >= zmax))/(B + 1) <= 0.05
    xm = np.where(r.random((B, k)) < pm, g1, g2)
    num = xm @ u; den = np.sqrt((xm**2) @ (u**2)*k/(k - 1))
    cnt["boot_mammen_stud"] += (1 + np.sum(np.abs(num/den).max(1) >= zmax))/(B + 1) <= 0.05
    xr = r.choice([-1.0, 1.0], size=(B, k))
    num = xr @ u
    # Rademacher, studentized around the bootstrap mean (centred residual form)
    cnt["boot_rad_stud"] += (1 + np.sum(np.abs(num/np.sqrt(((u**2).sum(0))*k/(k-1))).max(1) >= zmax))/(B + 1) <= 0.05
print(mode, n, reps, {key: round(val/reps, 4) for key, val in cnt.items()}, flush=True)
