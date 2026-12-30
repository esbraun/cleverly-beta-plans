"""Finding 14: how often a 3,200-draw pilot asks for more than 5,600 draws when the true SE ratios are the plan's."""
import sys, numpy as np
from tests.studies import repeated_sizing as s
from tests.studies.evidence.registry import Margins
m=Margins(); r=np.random.default_rng(14); corr=lambda l:np.eye(len(l)); N=int(sys.argv[1]) if len(sys.argv)>1 else 3200
for true in ([.986,.972,.979],[1.,1.,1.]):
    out=[]
    for _ in range(60):
        # normal estimates: ratio = SE / sd-hat, relative error 1/sqrt(2(N-1))
        x={f"x{i}__a{i}":t/np.sqrt(r.chisquare(N-1)/(N-1)) for i,t in enumerate(true)}
        try: v=s.calibration_replicates(m,x,N,corr)
        except ValueError: v=np.inf   # no size up to 50,000 meets the rule
        out.append(v)
    q=np.array(out,float); print(true,"asks > 5,600:",np.mean(q>5600),"median",np.median(q),"90th",np.sort(q)[53],"asks > 17,600:",np.mean(q>17600),"none found",np.isinf(q).sum())
