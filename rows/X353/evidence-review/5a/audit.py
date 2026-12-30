from screen import S,D,law,shipped
import csv,collections
name='k3_l2_none_competing'
e=next(e for e in S.estimands(name) if e.name=='ate_regimen[adverse vs never, death @ t=3]')
f=shipped()
print('declared',e.kind)
print(f[(f.design==name)&(f.family=='ltmle_in_sample')][['kind','ship']].to_string(index=False))
target='ltmle_in_sample_known-'+name+'-'+e.name+'__equal40__j11'
floors={(r.family,r.design,r.kind):r.ship for r in f.itertuples()}
def key(c):
 fit,d,rest=c.split('-',2)
 return S.family_of(fit),d,next(e.kind for e in S.estimands(d) if e.name==rest.split('__')[0])
controls={}
for r in csv.DictReader(open(D/'properties.csv')):
 c=r['cell'].rsplit('__',1)[0]
 if c==target:print('example',r['role'],r['decision_look'],r['requested_draws'],r['se_ratio_ci_upper'],r['se_ratio_bound'])
 if r['role']=='control' and int(c.rsplit('__j',1)[1])>=floors[key(c)]:controls[c]=float(r['se_ratio_bound'])
stats=collections.Counter()
for r in csv.DictReader(open(D/'properties.csv')):
 c=r['cell'].rsplit('__',1)[0]
 if c not in controls or r['role']=='control':continue
 u=float(r['se_ratio_ci_upper'])
 b=controls[c]
 stats['different looks']+=r['decision_look']!=r['requested_draws']
 stats['terminal>1.20']+=u>1.2
 stats['terminal*1.01 clears but deciding*1.01 fails']+=u*1.01<=1.2<b*1.01
 stats['terminal*1.01 clears but deciding*1.01 fails shared']+=u*1.01<=1.2<b*1.01 and key(c)[2].startswith(('rule','stochastic'))
print(stats)
print('above 40 missing:',len([v for v in floors.values() if v>=40]))
