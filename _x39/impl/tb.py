import numpy as np, tests.long_horizon_pilots as P, tests.long_horizon_design as D
root=P.default_scratch()/'x39-pilots'/P.key()
f=P._read_sample(root,'truth_boot'); f=f[f['failure']=='']
gated=set(D.gated_rows())
for st,g0 in f.groupby('stream',sort=False):
    lab=st.split('|')[1]; study,sc=lab.split(':',1)
    for e,g in g0.groupby('estimand'):
        if (study,sc,e) not in gated: continue
        c=g.covered.mean()
        if c<0.935:
            lo=(g.ci_lower>g.truth).mean(); hi=(g.ci_upper<g.truth).mean()
            # Wald counterpart in same stream
            base=e.replace('__bca','')
            w=g0[g0.estimand==base]
            wc=w.covered.mean() if len(w) else float('nan')
            print(f"{st[:60]} | {e}: cov {c:.4f} miss lo {lo:.4f} hi {hi:.4f} | wald {wc:.4f} | sparse {g.sparse_warning.mean():.2f} | n {g.n.iloc[0]}")
