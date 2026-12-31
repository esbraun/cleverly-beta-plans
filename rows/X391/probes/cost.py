from base import *
from screen import permits
for m in (3,5,8,10,16,20,30,60,100):
    a=np.random.default_rng([391,m,98]).integers(2,size=(10000,10,m),dtype=np.int64)
    k=a.sum(2)
    del a
    ok=(k.min(1)>0)&(k.max(1)<m)
    def refit(k):
        return ((k.min(1)>=8)&(10000*((k-1)/m**2).sum(1)>=8649*(k.mean(1)/m)**2*(1/np.maximum(k,1)).sum(1)))
    print(m,ok.sum(),10000*int(not permits(m,10)),(ok&(k.min(1)<8)).sum(),(np.minimum(k,m-k).min(1)<8).sum(),(~(refit(k)&refit(m-k))).sum())
for k in (5,10,15,20,30,50,300):
    sizes=np.array([[sum(j<k) for _,j in random_partition(n,5,seed=i)] for i in range(1000)])
    print('padded',k,((sizes.min(1)>0)&(sizes.min(1)<8)).sum())
