"""Rows of a rare feature (one per arm, 300 rows) in 200 resamples: which rank refusal does each meet?"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from cleverly.inference.bootstrap import bootstrap_indices

g=np.random.default_rng(1)
for R in (200,100000):
    n=300; k=g.multinomial(n,[1/n,1/n,1-2/n],size=R); both=((k[:,0]>0)&(k[:,1]>0)).mean(); none=((k[:,0]==0)&(k[:,1]==0)).mean()
    print(R,"neither",none,"one",1-both-none,"both",both)
