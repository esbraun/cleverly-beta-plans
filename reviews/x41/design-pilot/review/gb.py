import numpy as np, itertools
from scipy.special import expit
from tests.studies import sequential_baselines_laws as laws
rng=np.random.default_rng(1)
for law in (laws.G, laws.X):
    n=400000
    w=rng.uniform(-1,1,n); v=rng.binomial(1,laws.P_V,n).astype(float)
    for name, arms in laws.G_PLANS.items():
        l=np.zeros(n); a=np.zeros(n); prod=np.ones(n)
        for t in range(3):
            target = v if arms[t]=="V" else np.full(n,float(arms[t]))
            l = laws.L_W*w+laws.L_LAG*l+laws.L_A*a+rng.uniform(-1,1,n)
            p = expit(law.treatment_logit(w,v,l,a))
            g = np.where(target==1,p,1-p)
            a = target
            c = expit(law.retention_logit(w,l,a))
            prod = prod*g*c
        # among followers the weight is prod; share of follower mass with prod<0.01 = E[1{prod<.01}*prod]/E[prod]
        print(law.name, name, "min", prod.min().round(5), "P(prod<0.01 | followed)", round(float((prod*(prod<0.01)).sum()/prod.sum()),5), "P(prod<.02|f)", round(float((prod*(prod<0.02)).sum()/prod.sum()),5))
# D2
for d in (laws.D2, laws.D2S, laws.D2C):
    m=1
    for l1,a1,l2,a2 in itertools.product((0,1),(0,1),(0,1),range(3)):
        g1=d.p_a1(l1) if a1 else 1-d.p_a1(l1)
        m=min(m, g1*d.p_c1(l1,a1)*d.g2(l2,a1)[a2]*d.p_c2(l2,a2))
    print(d.name,"min cumulative product", round(m,4))
