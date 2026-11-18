"""glmstar 0.7.1 (imports as `glmnet`): LogNet on the standardized design, lambda_values=grid.
usage: bench_glmstar.py n p thresh"""
import sys
from survey_common import *
add_path("glmstar")
from glmnet import LogNet
from glmnet.paths.fastnet import FastNetControl
n, p = int(sys.argv[1]), int(sys.argv[2]); thresh = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-14
d = setup(n, p)
tr, kr = ours(d); print(f"ours {tr:.2f}s max kkt {kr:.1e}", flush=True)
m = LogNet(lambda_values=d.lams, standardize=False, fit_intercept=True,
           control=FastNetControl(thresh=thresh, maxit=10**8, fdev=0.0, devmax=1.0))
s = time.perf_counter()
m.fit(d.z, d.t, sample_weight=d.prob.w)
tg = time.perf_counter() - s
print("path length", m.coefs_.shape, "lambdas match", np.allclose(m.lambda_values_, d.lams))
report(f"glmstar thresh={thresh:g}", d, tg, m.intercepts_, m.coefs_)
