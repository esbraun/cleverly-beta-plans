import numpy as np,pandas as pd
from scipy.stats import hypergeom,norm
from tests.studies import few_cluster_sequential as seq,few_cluster_moments as fm
p=1-.0005**.01
print('pU',p,'tail',norm.sf(3.29))
def trial(n,mult,r=1.17,iid=.55,position=99,quiet=False):
 e=np.resize([-.05,.05],n)
 x=pd.DataFrame(dict(cell='c',estimate=.5+e,truth=.5,replicate=np.arange(n)))
 flag=np.arange(n)%200//2==position if mult>2 else np.arange(n)==199
 old=.05*r*(1+.01*np.resize([-1,-1,1,1],n))
 s=old*np.where(flag,mult,1.)
 for arm,v in [(fm.POSITIVE_ARM,s),(fm.CONTROL_ARM,old*iid/r*(1+.0001*np.resize([-1,1],n)))]:
  for k,val in zip(fm.ARM_FIELDS,[v,0,1,1,2*v]):x[k+'__'+arm]=val
 row=fm.moments(x,arms=[fm.POSITIVE_ARM,fm.CONTROL_ARM],audit=n).iloc[0]
 d=seq.decide(row,look=n,lost=0,heavy=False,licensed=True)
 b=d.statistics
 if quiet:return d.decision
 print(n,mult,d.decision,*[round(b[k],9) for k in ['C1_pass_bound','C2_point','C2_pass_bound','se_kurtosis']])
 return b['C2_pass_bound']
u=trial(1000,1)
print('screen',u*(1+p*.12),'pool', (5+40*1.02)/41)
for n in seq.LOOKS:trial(n,5)
for m in (1,1.2):
 for n in seq.LOOKS:trial(n,m,1,.79999)
h=hypergeom.pmf(0,8000,80,100)
print('miss',h,'ten',1-(1-h)**10)
print('paired bound with one doubling',1.01*np.exp(3.29*np.sqrt(.01*.99/100)/1.01))
print('scale weighting',1+.01*10/(.99+.01*10)*1,'vs',1+p)
# In each 200, put one flagged pair at uniform index 0..99.
# At the 5 looks there are exactly 1% flagged. Check both possible former SEs
# and every possible location in the first block, tiled over 8000.
for position in [0,1]:
 print('pair parity',position,[trial(n,5,position=position,quiet=True) for n in seq.LOOKS])
print('miss by uniform pair',.5,'ten independent',1-.5**10,'expected if all cells such',68552*.5)
print('exact multiplier check')
v=trial(1000,1,r=1.145)
print('product',v*1.0404)
for n in seq.LOOKS:trial(n,5,r=1.145)
