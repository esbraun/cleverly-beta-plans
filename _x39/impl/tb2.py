import numpy as np, tests.long_horizon_pilots as P
root=P.default_scratch()/'x39-pilots'/P.key()
f=P._read_sample(root,'truth_boot'); f=f[f['failure']=='']
for key in ['S2:categorical_k5|','S3:sdr_categorical_k5|']:
    g0=f[f.stream.str.contains(key,regex=False)]
    for e,g in g0.groupby('estimand'):
        sd=g.estimate.std(ddof=1); se=g.std_error.mean(); w=(g.ci_upper-g.ci_lower).mean()
        print(f"{key} {e:40s} cov {g.covered.mean():.4f} sd {sd:.5f} meanSE {se:.5f} ratio {se/sd:.3f} width/3.92sd {w/(3.92*sd):.3f}")
