import json,math,re
from pathlib import Path
base=Path('tests/canonical/two_fold')
page=Path('docs/technical-reference/cv-tmle.md').read_text(encoding='utf8').split('## One split of two folds')[1]
cal=['calibrated','over_conservative','k_effect','n_defect']
labels=['calibrated','over-conservative','fold effect','under-covers']
def nums(a,k=2):return ', '.join(f'{x:.{k}f}'.replace('-0.00','0.00') if round(x,k)==0 else f'{x:.{k}f}' for x in a)
def check(line):
 global n
 n+=1
 if line not in table:print('MISMATCH',line)
for i in (1,2):
 d=json.loads((base/f'round-{i}/reading.json').read_text())
 section=page.split('**Round 2:')[i-1]
 table=[[s.strip().replace('*','').replace(chr(96),'') for s in a.split('|')[1:-1]] for a in section.splitlines() if a.startswith('|')]
 n=0
 print('controls',sum(x['as_declared'] for x in d['controls'].values()),len(d['controls']))
 for name,c in d['cells'].items():
  z=c['looks'][-1]['numbers']
  def gate(k):return max((v for j,v in c['gates'].items() if j.endswith(str(k))),key=['pass','undetermined','defect'].index)
  check([name,nums(z['k2']['excess']),nums(z['k2']['shift']),gate(2),{None:'not due','covers':'within the margin','under_covers':'lost','undetermined':'undetermined'}[c['clause']],nums(z['k5']['excess']),gate(5)])
  for k,l in c['calibration'].items():
   check([name,k,nums([x['ratio'] for x in l]),nums([x['coverage'] for x in l],3),labels[max(cal.index(x['reading']) for x in l)]])
  a,b=(c['reported'][k] for k in ('2','10'))
  print(name,z['draws'],c['failed_fits'],'split',nums(a['split_variance'],4),'variance',nums([(x/y)**2 for x,y in zip(a['error_sd'],b['error_sd'])],4),'coverage gap',nums(z['k2']['coverage_difference'],5),'upper 2/5',*[round(z[k]['excess_upper'],5) for k in ('k2','k5')])
 print('table rows',n)
 for name,c in d['conditional'].items():
  print(name,c['clean'],nums([x['ratio'] for x in c['calibration']]),c['withheld']['2'],nums(c['numbers']['k2']['shift']),nums(c['numbers']['k2']['coverage_difference'],4))
 for name,c in d['reported'].items():
  if 'present' in name:print(name,c['withheld'])
 if i==1:
  e=d['cells']['blip:cs']['looks'][-1]['numbers']['k5']['excess']
  t=json.loads((base/'blip-current-se.json').read_text())['cells']['blip:cs']['log_sd_ratio']['folds']['5']
  rise=[math.expm1(2*(x+1.645*y))*(1+a) for a,x,y in zip(e,t['change'],t['change_se'])]
  print('rise',nums(rise,6),'projected',nums([x+y for x,y in zip(e,rise)],6))
print('coverage formula',math.erf(1.96/math.sqrt(2*1.04)))
