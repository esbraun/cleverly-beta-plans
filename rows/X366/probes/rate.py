import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from oracle import *
import cleverly; print("==", cleverly.__file__)
# 1. how often a random draw leaves a fold without weight
from cleverly.learners.crossfit import random_partition as rp
for V in (5,10):
    for m in (20,30,50,80):
        w=np.zeros(N,bool); w[:m]=True; hit=0
        for s in range(2000):
            a=rp(N,V,seed=s).assignment; hit+= np.unique(a[w]).size<V
        print("rate V",V,"positive rows",m,hit/2000)
