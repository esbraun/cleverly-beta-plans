"""Natural-course bracket when the estimated lambda_hi is below 1 (plan-n2 rev 4, 2.9).

Two equally weighted rows, two arms. r_hat * g_s_hat = 0.9 at every row and arm, which a
cross-fitted regression of 1/g_hat on W_{-j} can produce (Jensen holds only for the truth).
"""
import itertools

gs = [(0.5, 0.5), (0.9, 0.1)]
r = [(0.9 / 0.5, 0.9 / 0.5), (0.9 / 0.9, 0.9 / 0.1)]
lam_hi = max(ri * gi for rr, gg in zip(r, gs) for ri, gi in zip(rr, gg))
m = sum(1 / max(g) for g in gs) / len(gs)
bracket = (lam_hi * m - 1) / (m - 1)
best = max(
    ((sum(r[i][d[i]] for i in range(2)) / 2 - 1) / (sum(1 / gs[i][d[i]] for i in range(2)) / 2 - 1), d)
    for d in itertools.product(range(2), repeat=2)
)
F = lambda lam: sum(max(r[i][a] - lam / gs[i][a] for a in range(2)) for i in range(2)) / 2 + lam - 1
print(f"lambda_hi {lam_hi:.3f} m {m:.4f} bracket {bracket:.4f} lambda* {best[0]:.4f} rule {best[1]}")
print(f"F(bracket) {F(bracket):.4f}  F(bracket with max(lambda_hi,1)) {F((max(lam_hi,1)*m-1)/(m-1)):.4f}")
