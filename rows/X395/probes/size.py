"""Exact fixed-design probabilities. Use counts, no beta quantile approximation."""
from compare import evaluate, np
from scipy.stats import binom
R=4000
def lower(p):
    return int(binom.isf(.005,R,p))+1
def upper(p):
    return R-lower(1-p)
def side(p):
    return int(binom.isf(.005,R,p))
c=lower(.92)
a=side(.04)
m=upper(.03)
gain=lower(.03)
print('R min hits max tail max exposed min rescues',R,c,a,m,gain)
def check(x):
    return float(binom.sf(c-1,R,x))
def tail(x):
    return float(binom.cdf(a,R,x))
def benefit(x):
    return float(binom.sf(gain-1,R,x))
def cost(x):
    return float(binom.cdf(m,R,x))
print('nominal pass coverage tail',check(.95),tail(.025))
print('stress gain .05, ordinary exposure .01',benefit(.05),cost(.01))
print('design joint >=',1-4*(1-check(.95))-6*(1-tail(.025))-3*(1-benefit(.05))-(1-cost(.01)))
risks=[]
total=0
for k in ('rare','rare_r','trial_15b','lowcontrol'):
    d,n=evaluate(k,'three')
    rates=[d.new.sum()/n]
    probs=[check(rates[0])]
    if k=='lowcontrol':
        rates.append((d.on.sum()+n-len(d))/n)
        probs.extend([cost(rates[-1]),1-cost(1)])
    else:
        rates.extend([d.above.sum()/n,d.below.sum()/n,(d.new.sum()-d.hit.sum())/n])
        probs.extend([tail(rates[1]),tail(rates[2]),benefit(rates[3])])
    risks.extend(1-p for p in probs)
    hours=2*R*d.seconds.mean()/3600
    total+=hours
    print(k,list(map(float,rates)),probs,hours)
print('pilot joint >=',1-sum(risks),'CPU hours',total)
