import csv,gzip,collections
from pathlib import Path
d=Path('tests/canonical/few_cluster_longitudinal_designs')
x=Path('../plans/rows/X385/probes/rev4')
def rows(p):
 with (gzip.open if p.suffix=='.gz' else open)(p,'rt') as f: yield from csv.DictReader(f)
xs=list(rows(x/'entries.csv'))
order=[r for r in rows(x/'order.csv') if int(r['rank'])<=14]
print(len(xs),len(order),sum(int(r['entries']) for r in order))
print('curves',collections.Counter((r['kind'],r['queued']) for r in xs if not r['design'].endswith('end')))
print('queue',[(r['rank'],r['study'],r['design']) for r in order])
q={'k1_l2_none_end':('ltmle_in_sample',6),'k2_l2_censored_end':('ltmle_cross_fitted',5)}
for design,(fam,lo) in q.items():
 for stream in ('property','pilot'):
  subset=[r for r in rows(d/(stream+'-timing.csv')) if r['design']==design and int(r['clusters'])>=lo]
  print(design,stream,len(set((r['sizes'],r['clusters']) for r in subset)),len(subset),sum(float(r['cpu_seconds']) for r in subset)/3600, sum(float(r['cpu_seconds']) for r in subset if r['fit'].startswith(fam))/3600)
 print('gates',collections.Counter((r['sizes'],r['gated'],r['licensed']) for r in rows(d/'pilot-gates.csv.gz') if r['design']==design and r['fit'].startswith(fam) and int(r['clusters'])>=lo and not any(t in r['estimand'] for t in (['stochastic','first']+(['adverse','rule'] if lo==6 else [])))))
print('models only',set(r['design'] for r in order if r['study']=='msm')-set(r['design'] for r in order if r['study']=='designs'))
for design,(fam,lo) in q.items():
 def key(r): return (r['sizes'],r['clusters'])
 gated={key(r) for r in rows(d/'pilot-gates.csv.gz') if r['design']==design and r['fit'].startswith(fam) and int(r['clusters'])>=lo and r['gated']=='True' and not any(t in r['estimand'] for t in (['stochastic','first']+(['adverse','rule'] if lo==6 else [])))}
 print('active',design,len(gated),sum(float(r['cpu_seconds']) for r in rows(d/'property-timing.csv') if r['design']==design and r['fit'].startswith(fam) and key(r) in gated)/3600)
for r in order:
 if r['study']=='msm':
  print('identity dependencies',r['design'],collections.Counter(z['queued'] for z in xs if z['design']==r['design'] and not z['kind'].startswith('msm')))

