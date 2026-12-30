import numpy as np
from scipy.stats import t
rng=np.random.default_rng(743)
N=400
for m,H,c,weight in [(1,4,0,1),(2,4,5,1),(2,1,5,3),(2,1,0,3)]:
 # N control units cost 3 or 7 rounded. Rare level c or c+500.
 # For weight 3, duplicate each independent unit twice in a cluster.
 k=rng.binomial(N,.5,10000)
 j=rng.binomial(m,.1,10000)
 flat=(j==0)|(j==m)
 q=m*H*weight/(N+m*H*weight)
 mu=(1-q)*5+q*(c+50)
 pred=(1-q)*(3+4*k/N)+q*(c+500*j/m)
 se=(1-q)*4*np.sqrt(k/N*(1-k/N)/N*(N+m)/(N+m-1))
 hit=abs(pred-mu)<=t.ppf(.975,N+m-1)*se
 print(m,H,c,weight,flat.sum(),hit[flat].sum(),round(se.mean(),4),round(q*50,3))
# Common zero and boundary of the common-value test
for count in [0,17,18,19,300]:
 print(count,(count+2)/(N+2),(count+2)>=.05*(N+2))
