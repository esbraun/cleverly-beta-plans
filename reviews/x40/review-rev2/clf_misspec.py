"""X40 rev 2 re-review: is the degree-2 logistic classifier correctly specified for law P's ratio?

Law P, tau = 1 (node 1 only, A_0 = c_0 = 6, L_0 = 0), policy "up 12%" Scale(1.12, cap=u(L)).
Fits the declared degree-2 logistic candidate on (a, h, a*h, 1{piece}) plus a^2 to 2 x 200k stacked
rows (near-unpenalized), compares the fitted ratio with the exact one, and gives the bias of the
doubly robust estimator with that ratio and the wrong outcome GLM [1, A, W1], in units of the SE
at n = 2,000: bias = E[(r_hat - r)(m_0 - m_wrong)] at the observed (A, H).
"""
import numpy as np
from scipy.stats import norm, truncnorm
from sklearn.linear_model import LogisticRegression

UP, SD = 1.12, 1.5
rng = np.random.default_rng(4040)
def expit(x): return 1 / (1 + np.exp(-x))
n = 200_000
w = truncnorm.rvs(-2.5, 2.5, size=n, random_state=rng)
l = (rng.random(n) < expit(0.3 + 0.6 * w)).astype(float)
lo, hi, c = 4 + 2 * l, 8 + 2 * l, 6 + 2 * l
mu = c + 0.3 * w
def tn_pdf(x):
    z = norm.cdf((hi - mu) / SD) - norm.cdf((lo - mu) / SD)
    return np.where((x >= lo) & (x <= hi), norm.pdf((x - mu) / SD) / (SD * z), 0.0)
ua, ub = norm.cdf((lo - mu) / SD), norm.cdf((hi - mu) / SD)
a = mu + SD * norm.ppf(ua + rng.random(n) * (ub - ua))
d = np.where(UP * a <= hi, UP * a, a)
def true_ratio(b):
    shifted = np.where((b >= UP * lo) & (b < hi), tn_pdf(b / UP) / UP, 0.0)
    held = np.where(b >= hi / UP, tn_pdf(b), 0.0)
    return (shifted + held) / tn_pdf(b)
def features(b):
    p1 = (b < UP * lo).astype(float)
    p3 = (b >= hi / UP).astype(float)
    return np.column_stack([b, l, w, b * l, b * w, b * b, p1, p3])
X = np.vstack([features(a), features(d)])
y = np.concatenate([np.zeros(n), np.ones(n)])
clf = LogisticRegression(C=1e6, max_iter=5000).fit(X, y)
u = clf.predict_proba(features(a))[:, 1]
r_hat = u / (1 - u)
r0 = true_ratio(a)
regions = {"lower [l, 1.12 l)": a < UP * lo, "shifted": (a >= UP * lo) & (a < hi / UP), "held [u/1.12, u]": a >= hi / UP}
print(f"E[r0] {r0.mean():.4f}, E[r_hat] {r_hat.mean():.4f}; relative L2 error {np.sqrt(np.mean((r_hat - r0) ** 2)) / np.sqrt(np.mean(r0 ** 2)):.3f}")
for name, mask in regions.items():
    print(f"  {name}: share {mask.mean():.3f}; mean r0 {r0[mask].mean():.3f}; mean r_hat {r_hat[mask].mean():.3f}")
m0 = expit(0.5 - 0.45 * (a - c) + 0.9 * l + 0.3 * w)
yv = (rng.random(n) < m0).astype(float)
Z = np.column_stack([np.ones(n), a, w])
b = np.zeros(3)
for _ in range(25):
    p = expit(Z @ b)
    b = b + np.linalg.solve((Z * (p * (1 - p))[:, None]).T @ Z, Z.T @ (yv - p))
mw = expit(Z @ b)
md = expit(np.column_stack([np.ones(n), d, w]) @ b)
D = r0 * (yv - mw) + md - md.mean()
se = D.std() / np.sqrt(2000)
bias = np.mean((r_hat - r0) * (m0 - mw))
plug = md.mean() - np.mean(expit(0.5 - 0.45 * (d - c) + 0.9 * l + 0.3 * w))
print(f"wrong-GLM plug-in bias {plug:+.4f} ({abs(plug)/se:.1f} SE); DR bias with the fitted degree-2 classifier {bias:+.4f} ({abs(bias)/se:.2f} SE); SE at n=2000 {se:.4f}")
