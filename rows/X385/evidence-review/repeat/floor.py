import csv,math,random
from collections import Counter
for name in ('designs','msm'):
 path='tmle/tests/canonical/few_cluster_longitudinal_'+name+'/'
 c=Counter()
 for r in csv.DictReader(open(path+'properties.csv')):
  if r['role']=='positive':
   c['lost']+=int(r['decision_lost'])>0
   c['open']+=r['gated_decision']=='open'
   c['early']+=int(r['decision_look'])<3000
 print(name,c,sum(1 for r in csv.DictReader(open(path+'property-not-decided.csv'))))
g=random.Random(385)
# 8000 requested, 40 lost, 10 newly withheld. Positive SE 1, error +/-1.
# C1 with 40 imputed pairs at the maximum IID SE
for m in [.79,.795]:
 s=[g.uniform(m-.08,m+.08) for i in range(7950)]
 for high in [1.6,max(s)]:
  a=s+[high]*40
  u=sum(a)/len(a)
  b=u*math.exp(2.584*math.sqrt(sum((x-u)**2 for x in a))/sum(a))
  print(m,round(high,5),round(b,6),b<.8)
