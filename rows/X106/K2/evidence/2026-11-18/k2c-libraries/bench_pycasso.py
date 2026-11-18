"""pycasso 2.0.1 (picasso), built from sdist (no wheels on PyPI).  No sample_weight: unit weights only.
usage: bench_pycasso.py n p prec"""
import sys
from survey_common import *
add_path("pycasso")
import pycasso
n, p, prec = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
d = setup(n, p)
s = time.perf_counter()
m = pycasso.Solver(d.z, d.t, lambdas=np.asarray(d.lams), family="binomial", penalty="l1", useintercept=True,
                   standardize=False, prec=prec, max_ite=100000)
m.train()
tg = time.perf_counter() - s
c = m.coef()
beta = np.asarray(c["beta"]); icpt = np.asarray(c["intercept"])
print("beta", beta.shape, "intercept", icpt.shape, "fitted lambdas", m.nlambda)
K = beta.shape[0]
d.lams = d.lams[:K]
report(f"pycasso prec={prec:g} ({K}/99 of {len(d.lams)} penalties fitted)", d, tg, icpt, beta)
