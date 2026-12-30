import numpy as np
for m in (15,60):
    empty=single=both=0
    for seed in range(m):
        a=np.random.default_rng(seed).integers(0,2,300)[:60]
        r=np.random.default_rng(seed)
        r.integers(0,2,60)
        w=r.random(60)>=(.2 if seed%2 else .7)
        cells=[len(set(a[j[w[j]]])) for j in
               np.array_split(np.random.RandomState(seed).permutation(60),8)]
        empty+=0 in cells
        single+=1 in cells
        both+=0 in cells and 1 in cells
    print(m,empty,single,both,8*empty+3*single-2*both)
