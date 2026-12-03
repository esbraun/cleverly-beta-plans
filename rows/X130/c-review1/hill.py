import numpy as np, math
def hill(r):
    k=len(r); q=math.ceil(math.sqrt(k)); s=np.sort(r)[::-1]
    return 1/np.mean(np.log(s[:q]/s[q]))
rng=np.random.default_rng(3); n=1000; R=4000
for T in (1,2,3):
    w=[]
    for _ in range(R):
        e=rng.normal(size=(n,T)); logC=(0.5*e-0.125).sum(1)
        w.append(hill(np.exp(logC))<2.5)
    print("shift 0.5, true cumulative ratio over",T,"nodes: warning rate",np.mean(w))
