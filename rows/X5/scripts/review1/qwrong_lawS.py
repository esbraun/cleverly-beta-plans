# Law S (plan 5.2), q drops A. Predicted limit bias of theta(1,0) if u were built by Lemma 1 (untargeted q, g,h,r,b right):
# R = -E_W[ sum_z u(z,1,W) (q1-q)(z|1,W)^2 / q(z|1,W) ]; under the plan's u it is 0. Also MC EIF SD of theta(1,0) at n=2000.
import numpy as np
from sklearn.linear_model import LogisticRegression
rng = np.random.default_rng(7); ex = lambda x: 1/(1+np.exp(-x)); N = 400_000
W1, W2 = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N); W3 = rng.binomial(1, .5, N)
pg = ex(-.2+.8*W1-.6*W2+.4*W3); A = rng.binomial(1, pg)
qz = lambda a: ex(-.4+1.0*a+.6*W1+.3*W3); Z = rng.binomial(1, qz(A))
pm1 = lambda a, z: ex(-.3+.9*a+.8*z-.5*W2)
by = lambda a, z, m1, m2: ex(-.8+.5*a+.6*z+.5*m1+.4*m2+.3*a*m2+.4*W1-.3*W2+.2*W3)
q1fit = LogisticRegression(C=1e8, max_iter=1000).fit(np.c_[W1, W2, W3], Z)   # q without A
q1 = q1fit.predict_proba(np.c_[W1, W2, W3])[:, 1]
gh_x, gh_w = np.polynomial.hermite_e.hermegauss(30); gh_w = gh_w/gh_w.sum()
def Eb(a_out, z_out, a_med):   # E[b(a_out, z_out, M, W) | A = a_med, W], M marginal over Z ~ q(.|a_med)
    tot = 0
    for zz in (0, 1):
        pz = qz(a_med) if zz else 1-qz(a_med)
        for m1 in (0, 1):
            p1 = pm1(a_med, zz) if m1 else 1-pm1(a_med, zz)
            mu = .5*a_med+.6*zz+.4*m1+.3*W1
            tot = tot + pz*p1*sum(w*by(a_out, z_out, m1, mu+x) for x, w in zip(gh_x, gh_w))
    return tot
u1, u0 = Eb(1, 1, 0), Eb(1, 0, 0)
q = qz(1)
R = -np.mean(u1*(q1-q)**2/q + u0*(q1-q)**2/(1-q))
print(f"law S, q drops A: mean |q1-q|(a'=1) = {np.mean(abs(q1-q)):.3f}; Lemma-1-u limit bias of theta(1,0) = {R:+.5f}")
# EIF SD of theta(1,0) by MC at the truth: needs Y, M and c
M1 = rng.binomial(1, pm1(A, Z)); M2 = rng.normal(.5*A+.6*Z+.4*M1+.3*W1, 1); Y = rng.binomial(1, by(A, Z, M1, M2))
def pdens(a, z):  # p(m1, m2 | a, z, w) at observed M
    p1 = np.where(M1 == 1, pm1(a, z), 1-pm1(a, z)); mu = .5*a+.6*z+.4*M1+.3*W1
    return p1*np.exp(-(M2-mu)**2/2)
pstar = qz(0)*pdens(0, 1) + (1-qz(0))*pdens(0, 0)          # p(m | a*=0, w)
c = pstar/pdens(1, Z)
v0 = sum((qz(1) if zz else 1-qz(1))*Eb(1, zz, 0) for zz in (0, 1))  # v(a*, w)
Ytil = sum((qz(1) if zz else 1-qz(1))*by(1, zz, M1, M2) for zz in (0, 1))
D = (A == 1)/pg*c*(Y-by(1, Z, M1, M2)) + (A == 1)/pg*(u1-u0)*(Z-qz(1)) + (A == 0)/(1-pg)*(Ytil-v0) + v0
sd = D.std()/np.sqrt(2000)
print(f"EIF SD of theta(1,0) at n=2000: {sd:.5f}; Lemma-1-u bias in SD units: {R/sd:+.2f}")
