"""P12: exact hand checks of the bound's representer and DR nu2 off the plain ATE (findings-review gap 1):
ATT, ATC (share P(A=c), observed arm indicator), a stratum value (1{S=s}/p, m/p^2, sigma2 masked by R),
a response mechanism (Delta/(g pi), R = Delta). Each term vanishes on the ATE path, so each check is a
nonzero witness; a mutation of each (drop the share, drop the mask, drop pi) is printed and must differ."""
import numpy as np, pandas as pd, warnings
warnings.simplefilter("ignore")
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, ATT, ATC, CausalStudy, PointTreatment

rng = np.random.default_rng(5); n = 1500
W = rng.normal(size=(n, 3)); S = (rng.uniform(size=n) < 0.4).astype(int)
A = rng.binomial(1, expit(0.7 * W[:, 0] - 0.5 * S))
Y = A * (1 + 0.5 * S) + W[:, 0] + 0.5 * W[:, 1] + S + rng.normal(size=n)
D = rng.binomial(1, expit(1.5 + 0.5 * W[:, 1] - 0.4 * A))
df = pd.DataFrame({"W1": W[:, 0], "W2": W[:, 1], "W3": W[:, 2], "S": S, "A": A, "Y": Y})
LR = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=0)
adj = ("W1", "W2", "W3", "S")
Xg = df[list(adj)].to_numpy()
g = LogisticRegression(max_iter=1000).fit(Xg, A).predict_proba(Xg)[:, 1]

def report(label, el, alpha, m, R=None, mutations=()):
    nu2 = np.mean(2 * m - alpha ** 2)
    print(f"{label}: representer max|diff| {np.max(np.abs(np.asarray(el.riesz_representer) - alpha)):.2e}; nu2 lib {el.nu2:.10f} hand {nu2:.10f} rel {el.nu2/nu2-1:.1e}")
    for name, (a2, m2) in mutations:
        print(f"   mutation '{name}': nu2 {np.mean(2*m2 - a2**2):.6f} (must differ from {el.nu2:.6f})")

st = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj))
for est, c in ((ATT(), 1), (ATC(), 0)):
    fit = st.estimate(est, **LR); key = list(fit.estimates)[0]; el = fit.sensitivity.elements(estimand=key)
    p = np.mean(A == c)
    if c == 1:
        alpha = A / p - (1 - A) * g / ((1 - g) * p); m = (A / p) * (1 / p + g / ((1 - g) * p))
        alpha_bad = A / g - (1 - A) / (1 - g); m_bad = (A / p) * (1 / g + 1 / (1 - g))
    else:
        alpha = A * (1 - g) / (g * p) - (1 - A) / p; m = ((1 - A) / p) * ((1 - g) / (g * p) + 1 / p)
        alpha_bad = alpha; m_bad = (1 - g) * ((1 - g) / (g * p) + 1 / p) / p   # fitted share in place of the observed indicator
    report(key, el, alpha, m, mutations=[("ATE representer" if c else "fitted g_c for 1{A=c}", (alpha_bad, m_bad))])
    b = fit.sensitivity.omitted_confounding(estimand=key, cf_y=0.05, cf_d=0.05)
    S_ = np.sqrt(el.sigma2 * el.nu2); s = np.sqrt(0.05 * 0.05 / 0.95)
    print(f"   bound [{b.lower:.8f},{b.upper:.8f}] hand [{fit[key].psi - s*S_:.8f},{fit[key].psi + s*S_:.8f}]")

stS = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj, strata=("S",)))
fit = stS.estimate(ATE(), **LR); key = "ate[S=1]"; el = fit.sensitivity.elements(estimand=key)
ps = np.mean(S == 1); a0 = A / g - (1 - A) / (1 - g); m0 = 1 / g + 1 / (1 - g)
alpha = a0 * (S == 1) / ps; m = m0 * (S == 1) / ps ** 2
report(key, el, alpha, m, mutations=[("share dropped", (a0 * (S == 1), m0 * (S == 1))), ("mask dropped", (a0 / ps, m0 / ps ** 2))])
Qfit = LinearRegression().fit(np.column_stack([A, Xg]), Y)
print("   sigma2 lib", el.sigma2, " masked-residual hand (initial Q):", np.mean((S == 1) * (Y - Qfit.predict(np.column_stack([A, Xg]))) ** 2),
      " unmasked:", np.mean((Y - Qfit.predict(np.column_stack([A, Xg]))) ** 2))

dm = df.assign(D=D, Y=np.where(D == 1, Y, np.nan))
stD = CausalStudy(dm, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj, missingness="D"))
fit = stD.estimate(ATE(), missingness_learner=LogisticRegression(max_iter=1000), **LR); el = fit.sensitivity.elements()
pi_ = LogisticRegression(max_iter=1000).fit(np.column_stack([Xg, A]), D).predict_proba(np.column_stack([Xg, A]))[:, 1]
pi_b = LogisticRegression(max_iter=1000).fit(np.column_stack([A, Xg]), D)
pi1 = pi_b.predict_proba(np.column_stack([np.ones(n), Xg]))[:, 1]; pi0 = pi_b.predict_proba(np.column_stack([np.zeros(n), Xg]))[:, 1]
alpha = D * (A / (g * pi1) - (1 - A) / ((1 - g) * pi0)); m = 1 / (g * pi1) + 1 / ((1 - g) * pi0)
report("ate (response)", el, alpha, m, mutations=[("pi dropped", (D * a0, m0))])
print("   features", fit.sensitivity.omitted_confounding().features)
