"""Pairs a constant apart on ordinary rows, log-ratio: refused here, and on main?"""
from lib import *
seen=[]
if hasattr(ec,'_pair_lost'):
    raw=ec._pair_lost; ec._pair_lost=lambda *x:(seen.append(raw(*x)) or seen[-1])
for n in (240,600):
  for off in (1e-7,3e-8,1e-8):
    for seed in range(20):
        rng=np.random.default_rng(seed); seen.clear(); d=frame(rng.choice([-1.,-.5,.25,1.],n),seed=seed)
        o=read(d.assign(Z=d.S+off),'log_ratio'); print(n,off,seed,o[0],'%.4e %.2e'%o[1:3],o[3],['share %.1e ratio %.2g'%x[:2] for x in seen])
