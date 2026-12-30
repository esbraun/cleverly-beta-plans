import csv,gzip
p='tmle/tests/canonical/few_cluster_longitudinal_designs/'
for row in csv.DictReader(gzip.open(p+'pilot-gates.csv.gz','rt')):
 if row['design']=='k3_l3_none_survival' and row['sizes']=='equal40' and row['clusters']=='39' and 'rule @ t=3]' in row['estimand'] and 'cross_fitted' in row['fit'] and 'vs' not in row['estimand']:
  print({k:row[k] for k in ['fit','estimand','gated','licensed','deferred','heavy']},flush=True)
import ast
a=ast.parse(open('tmle/tests/studies/evidence/registry.py',encoding='utf8').read())
for n in a.body:
 if isinstance(n,ast.FunctionDef) and n.name=='registered':
  print([len(i.elts) for i in ast.walk(n) if isinstance(i,ast.Tuple) and len(i.elts)>100])

