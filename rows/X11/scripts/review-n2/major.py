import numpy as np
rng=np.random.default_rng(0); worst=np.inf; bad=0; badnp=0
for _ in range(200000):
    k=rng.integers(2,5); g=rng.dirichlet(np.ones(k)); 
    K=np.zeros(k) if rng.random()<.2 else (np.eye(k)[rng.integers(k)] if rng.random()<.3 else rng.dirichlet(np.ones(k)))
    x=1-2*K; sup=(K**2/g).sum()+np.max(x/g)
    # brute-force sup over simplex vertices is exact by convexity; also check random mixtures don't exceed
    pis=rng.dirichlet(np.ones(k),size=50); val=(((pis-K)**2)/g).sum(1).max()
    assert val<=sup+1e-9
    xp=np.maximum(x,0); kap=K**2+xp; M=(kap/g).sum()-(xp.sum()-xp.max())
    worst=min(worst,M-sup); bad+=M<sup-1e-12
    Mnp=((K**2+x)/g).sum()-(x.sum()-x.max()); badnp+=Mnp<sup-1e-12
print("M>=sup violations:",bad,"min(M-sup)=%.3g"%worst,"| without positive part violations:",badnp)
