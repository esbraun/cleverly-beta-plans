from base import *
for k in (5,10,15,20,30,50,300):
    sizes=np.array([[sum(j<k) for _,j in random_partition(n,5,seed=i)] for i in range(1000)])
    print(k,(sizes.min(1)>0).sum(),(sizes.min(1)==1).sum())
for m in (3,5,8,10,16,20,30,60):
    a=np.random.default_rng([391,m,98]).integers(2,size=(10000,10,m))
    k=a.sum(2)
    ok=(k.min(1)>0)&(k.max(1)<m)
    print(m,ok.sum(),(ok&(k.min(1)==1)).sum(),(ok&(k.min(1)<8)).sum(),(ok&(np.minimum(k,m-k).min(1)<8)).sum())
