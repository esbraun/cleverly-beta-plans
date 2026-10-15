import numpy as np, warnings
warnings.filterwarnings("ignore")
from econml.panel.dml import DynamicDML
from sklearn.linear_model import LinearRegression, LogisticRegression
rng = np.random.default_rng(2)
n, m = 4000, 2
def softmax_draw(lin):
    p = np.exp(lin); p /= p.sum(1, keepdims=True)
    u = rng.random(len(p))[:,None]
    return (u > np.cumsum(p,1)).sum(1)
S1 = rng.normal(size=n)
A1 = softmax_draw(np.column_stack([np.zeros(n), 0.8*S1, -0.6*S1+0.3]))
S2 = 0.5*S1 + 0.7*(A1==1) - 0.5*(A1==2) + rng.normal(size=n)
A2 = softmax_draw(np.column_stack([np.zeros(n), 0.6*S2 + 0.4*(A1==1), -0.7*S2 + 0.5*(A1==2)]))
Y = 1.0*(A1==1) + 2.0*(A1==2) + 0.5*(A2==1) - 1.0*(A2==2) + S2 + S1 + rng.normal(size=n)*(1+np.abs(S1))
groups = np.repeat(np.arange(n), m)
T = np.column_stack([A1, A2]).reshape(-1)
Yl = np.repeat(Y, m)
W = np.zeros((n*m, 4))
W[0::2, 0] = S1
W[1::2] = np.column_stack([S1, (A1==1), (A1==2), S2])
est = DynamicDML(model_y=LinearRegression(), model_t=LogisticRegression(C=1e6, max_iter=2000), discrete_treatment=True, cv=2, random_state=0)
est.fit(Yl, T, W=W, groups=groups, cache_values=True)
cov_e = est._ortho_learner_model_final.model_final_._param_var
coef = est._ortho_learner_model_final._get_coef_()
print("coef", coef)
Yres, Tres = est._cached_values.nuisances
pf0, pf1 = np.arange(0, n*m, 2), np.arange(1, n*m, 2)
Z = {(0,0): Tres[pf0,:,0], (1,0): Tres[pf1,:,0], (1,1): Tres[pf1,:,1]}
Yt = {0: Yres[pf0].ravel(), 1: Yres[pf1].ravel()}
th = [coef[0:2], coef[2:4]]
eps1 = Yt[1] - Z[(1,1)]@th[1]
eps0 = Yt[0] - Z[(0,0)]@th[0] - Z[(1,0)]@th[1]
psi = np.hstack([Z[(0,0)]*eps0[:,None], Z[(1,1)]*eps1[:,None]])
Jt = np.zeros((4,4))
Jt[0:2,0:2] = Z[(0,0)].T@Z[(0,0)]/n; Jt[0:2,2:4] = Z[(0,0)].T@Z[(1,0)]/n
Jt[2:4,2:4] = Z[(1,1)].T@Z[(1,1)]/n
Je = Jt.copy(); Je[0:2,2:4] = (Z[(1,0)].T@Z[(0,0)]/n)  # econml orientation
Sig = psi.T@psi/n
for name, J in [("correct", Jt), ("blockT", Je)]:
    Ji = np.linalg.inv(J); c = Ji@Sig@Ji.T/n
    print(name, np.sqrt(np.diag(c)))
print("econml ", np.sqrt(np.diag(cov_e)))
print("score mean", psi.mean(0))
print("offdiag block correct\n", Jt[0:2,2:4], "\n econml-orient\n", Je[0:2,2:4])
