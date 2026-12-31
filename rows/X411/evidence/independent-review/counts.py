import numpy as np, csv, collections,re
from math import comb
for known,n,s in [(True,1200,.08),(False,6000,.04)]:
 b=[]
 for i in range(400):
  r=np.random.default_rng([4111,i]); x=r.binomial(1,s,n); g=np.where(x,.01,.5)
  a=r.binomial(1,g); y=r.binomial(1,.1+.55*x*a)
  if known and (x*a).sum():continue
  b.append([a.sum(),min(np.bincount(a*2+y)),x.sum(),(x*a).sum(),sum(a*(1-x))])
 print('known',known,'min/max',np.min(b,0),np.max(b,0))
for p in [.88,.89,.90,.92,.95]:
 print(p,sum(comb(300,i)*p**i*(1-p)**(300-i) for i in range(270,301)))
for study in ['point_estimands','longitudinal_designs','longitudinal_msm']:
 groups=collections.defaultdict(list)
 with open('tmle/tests/canonical/few_cluster_'+study+'/properties.csv') as f:
  for d in csv.DictReader(f):
   k=d['cell']
   if d['role']!='positive' or 'learned_rule' in k:continue
   j=int(re.search('__j([0-9]+)',k)[1])
   if j<20:continue
   sh=(float(d['replicates'])-float(d['withheld_draws']))/float(d['requested_draws'])
   if not sh:continue
   cov=float(d['all_draw_coverage'])/sh
   groups[sh>=.98].append((cov,k,sh))
 for key,l in groups.items():
  print(study,key,len(l),sum(v[0]<.90 for v in l),sorted(l)[:2])
