import numpy as np
rng = np.random.default_rng(413)
n, B, R = 10000, 2000, 40000
k = rng.binomial(n, .5, R)
def toc(p): return .4 * (.5 - abs(p - .5))
se = np.empty(R); band = np.empty(R, bool)
for i in range(0, R, 200):
    h = k[i:i+200, None]; j = rng.hypergeometric(h, n-h, n//2, size=(len(h), B))
    d = abs(2*j-n//2); e = abs(h-n//2)
    band[i:i+len(h)] = (abs(d-e) < e).sum(axis=1) < 1901
    se[i:i+len(h)] = toc(j/(n//2)).std(axis=1, ddof=1)
hit = abs(toc(k/n) - .2) <= 1.959963984540054 * se; edge = k == n//2
print(hit.mean(), edge.sum(), hit[edge].mean(), hit[~edge].mean(), band.mean())
# worst law: limit a Z1 + b|Z| + c Z, half-sample SD; coverage over a, c with b=1
Z=rng.normal(size=20000); W=rng.normal(size=400); w=[]
for c in (0,.3,.6,1,2):
    for a in (0,.3,.6,1):
        X=rng.normal(size=20000); L=a*X+abs(Z)+c*Z; f=abs(Z[:,None]+W)-abs(Z)[:,None]+c*W; s=np.sqrt(a*a+f.var(1)); w.append((round(float((abs(L)<=1.96*s).mean()),3),a,c))
print(sorted(w)[:6])
