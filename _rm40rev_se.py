import pandas as pd, numpy as np, glob
base=r'C:/Users/erics/Documents/Projects/cleverly-beta-plans/_drdr_runs/'
rng=np.random.default_rng(1)
for pat in ['qwrong_gglm_n1000','qwrong_gglm_n4000','qwrong_gglm_n16000*','qwrong_gglmcf_n4000','qwrong_gknown_n4000*','qwrong_gslow_n*','qslow2_gwrong2_n*']:
    fs=sorted(glob.glob(base+pat+'.csv'))
    d=pd.concat([pd.read_csv(f,float_precision='round_trip') for f in fs])
    for (n),g in d[d.estimand=='ate'].groupby('n'):
        g=g.drop_duplicates(['rep']) if False else g
        e=g.psi.values; s=g.se.values; R=len(e)
        rho=s.mean()/e.std(ddof=1)
        idx=rng.integers(0,R,(2000,R))
        bs=s[idx].mean(1)/e[idx].std(1,ddof=1)
        lo,hi=np.percentile(bs,[0.5,99.5])
        bias=(e-g.truth.values).mean()/e.std(ddof=1)
        print(f"{pat:24s} n={n:6d} R={R:5d} rho={rho:.3f} 99%=[{lo:.3f},{hi:.3f}] bootsd={bs.std():.4f} rho/sqrt(2R)={rho/np.sqrt(2*R):.4f} bias/SD={bias:+.3f} cov={g.covered.mean():.3f} secs={g.secs.mean():.2f} nonconv={(~g.converged.astype(bool)).sum()} exits={g.exit.value_counts().to_dict()}")
