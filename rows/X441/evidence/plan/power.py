from scipy.stats import binom
n=16000
loss=0.
for cell,p0,p,count,neg in [('ordinary',.925,.95,2,False),('small12, reverse, grouped, fold',.92,.94,4,False),('small8',.92,.93,1,False),('old small12',.92,.90,1,True)]:
    k=int(binom.ppf(.995,n,p0))+1
    assert binom.sf(k-1,n,p0)<=.005<binom.sf(k-2,n,p0)
    prob=binom.cdf(k-1,n,p) if neg else binom.sf(k-1,n,p)
    print(cell,k,p,prob)
    loss+=count*(1-prob)
print('family bound',1-loss)
assert loss<.1
