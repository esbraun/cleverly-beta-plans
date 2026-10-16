import numpy as np, tests.long_horizon_pilots as P
root=P.default_scratch()/'x39-pilots'/P.key()
f=P._read_sample(root,'truth_boot'); f=f[f['failure']=='']
for key in ['S2:categorical_k5|','S3:sdr_categorical_k5|','S2:categorical_k5_static|']:
    g0=f[f.stream.str.contains(key,regex=False)]
    for e,g in g0.groupby('estimand'):
        if not e.endswith('__bca'): continue
        mid=(g.ci_upper+g.ci_lower)/2; shift=(mid-g.estimate)/g.std_error
        hw=(g.ci_upper-g.ci_lower)/2/g.std_error
        t=(g.estimate-g.truth)/g.std_error
        print(f"{key[:24]:24s} {e:36s} cov {g.covered.mean():.4f} shift mean {shift.mean():+.3f} sd {shift.std():.3f} halfwidth/SE mean {hw.mean():.3f} sd {hw.std():.3f} | t sd {t.std():.3f} t mean {t.mean():+.3f}")
