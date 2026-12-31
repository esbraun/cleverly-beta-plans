exec(open("scratch/laws.py").read().split("def run")[0])
for m,q in [(7,.25),(7,.35),(8,.25),(6,.3),(25,.15),(12,.2),(25,.005),(6,.4)]:
 d=np.exp(I([[m,max(.01,q)]]))[0]
 print(m,q,d,worst(m,d,q),solve((m,q)),flush=True)
from scipy.stats import binom
for p in (.85,.87,.88,.9,.91,.92):
 print(p,binom.sf(1765,2000,p))
print(binom.sf(1764,2000,.87))
print(half_followers(np.r_[60,np.full(950,2)],np.full(951,.5)))
for c in [np.repeat([8.,4.],32),np.repeat([4.,8.],32)]:
 g=8/c**2
 print(half_followers(c,g),scan(c,g,c*g,np.full(64,.5),np.ones(64)*36,2304,64,1))

