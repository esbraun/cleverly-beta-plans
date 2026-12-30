from pathlib import Path
import csv,gzip,collections
from tests.studies import few_cluster_longitudinal_looks as K
from cleverly import _longitudinal_floors as L
d=Path('tests/canonical/few_cluster_longitudinal_designs')
low={(a,f"k{b[0]}_l{'c' if b[1]=='continuous' else b[1]}_{b[2]}_{b[3]}",k):v for a,b,k,v in L.ENTRY_RAISES}
for r in csv.DictReader((d/'point-floors.csv').open()):
 low.setdefault((r['family'],r['design'],r['kind']),int(r['floor']))
from tests.studies import few_cluster_longitudinal_designs as S
kinds={(b,e.name):e.kind for b in {q[1] for q in low} for e in S.estimands(b)}
selected={('ltmle_cross_fitted','k2_l2_censored_end'):('arm_mean_always_never','contrast_always_never','rule_mean','rule_contrast'),('ltmle_in_sample','k1_l2_none_end'):('arm_mean_always_never','contrast_always_never')}
def key(r): return (r['design'],r['sizes'],int(r['clusters']))
for mode in ('supported','static'):
 active=set()
 take={(a,b,k):v for (a,b,k),v in low.items() if v<40 and (k in selected.get((a,b),()) if mode=='supported' else not k.startswith(('rule','stochastic')))}
 todo={key(r) for r in csv.DictReader((d/'property-timing.csv').open()) if any(b==r['design'] and int(r['clusters'])>=c for (a,b,k),c in take.items())}
 with gzip.open(d/'pilot-gates.csv.gz','rt') as f:
  for r in csv.DictReader(f):
   a=r['fit'].rsplit('_',1)[0]
   if r['gated']=='True' and key(r)[2]>=take.get((a,r['design'],kinds[r['design'],r['estimand']]),99): active.add(key(r))
 print(mode,len(todo),len(active),len(todo-active),sorted(todo-active)[:2])
import tempfile
with tempfile.TemporaryDirectory(dir='../scratch') as t:
 p=Path(t)
 for name in [K.LOOKS_FILE,'property-lost.csv','key.csv']:
  (p/name).write_bytes(b'cell\n')
 files=K.key_files(p)
 try: files.moments.groupby('cell')[['qc1','nq']].sum()
 except Exception as ex: print(type(ex).__name__,ex)
 print('skip if verified empty',files.looks.empty and not files.moments.size)
