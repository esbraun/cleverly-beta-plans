from base import *
parts=[j for _,j in random_partition(n,5,seed=0)]
def state(i):
    cells=[set(a[j[w[j]]]) for j in i[parts]]
    return -1 if any(len(c)==1 for c in cells) else int(not all(cells))
for k in range(n):
    w=np.roll(np.arange(n)<24,k)
    if state(np.arange(n))==0 and any(state(np.random.default_rng(q).integers(n,size=n))==1
        for q in np.random.SeedSequence(0).spawn(60)): break
print(k)
v=[state(np.random.default_rng(q).integers(n,size=n))
   for q in np.random.SeedSequence(0).spawn(1000)]
print(v.count(1),v.count(0),v.index(1))
if state(np.arange(n))==0:
    b=fit(d.assign(w=w*1.),t="att",targeting_scheme="fold",
          n_bootstrap=60,n_jobs=1,g_bounds=(.05,.95))
    b=b.single() if hasattr(b,"single") else b
    q=b.bootstrap
    print(q.n_failed,np.round(q.interval('att').ci,6))
    if len(q.draws['att'])==sum(j>=0 for j in v[:60]):
        old=q.draws['att'][np.array([j for j in v[:60] if j>=0])==0]
        print(np.round(np.quantile(old,[.025,.975]),6))
