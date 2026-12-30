from pathlib import Path
import json,re,csv,hashlib
from functools import lru_cache
base=Path(__file__).parent
rows=json.loads((base/'rows.json').read_text())
dirs={s:Path('tests/canonical')/p for s,p,*_ in (line.split() for line in (base/'inventory.txt').read_text().splitlines())}
@lru_cache(None)
def manifest(s):return json.loads((dirs[s]/'manifest.json').read_text(encoding='utf8'))
@lru_cache(None)
def tokens(s):
 found=set(manifest(s)['configuration'])|set(manifest(s)['configuration'].get('scenarios',{}))
 for p in dirs[s].glob('*.csv'):
  with p.open(encoding='utf-8-sig',newline='') as file:
   for r in csv.DictReader(file):
    for field,x in r.items():
     if x and field and re.search('scenario|property|cell|estimand|name|group|setting|law|method|target|fit|scene',field):
      found.add(str(x))
 return found
def number(name,pattern):
 t=Path('tests/studies/'+name+'.py').read_text(encoding='utf8')
 return int(re.search(pattern,t).group(1))
def count(id,sl,c):
 s=sl[0];g=id.split('.')[0]
 cfg=lambda s:manifest(s)['configuration']
 if g=='T02':s='five-fold-cvtmle'
 if g=='G42' and id in ['G42.two_nodes','G42.covariate_feature']:s=sl[1]
 d=cfg(s); t=json.dumps(d)
 n=d.get('outer_folds',d.get('n_folds',d.get('n_folds_cross_fitted')))
 b=d.get('repeats',1)
 def m(pattern):return int(re.search(pattern,t).group(1))
 def src(file,pattern):return (number(file,pattern),1,'source')
 if id=='T10.fold_evaluated':return src('clustered_unequal_properties',r'COVARIATE_FOLDS = (\d+)')
 if g in ('T11','D05'):return src('clustered_few_cluster_tmle',r'N_FOLDS = (\d+)')
 if g=='T14':return src('stratified_tmle_properties',r'n_folds=(\d+)')
 if g=='T16':return src('stratified_incremental_msm_properties',r'NATURAL_COURSE_FOLDS = (\d+)')
 if g=='T-point-mtp-tuning':return src('canonical_point_mtp_tuning',r'folds = (\d+) if cell')
 if g=='T32':return src('canonical_known_mechanism',r'"n_folds": (\d+)')
 if g in ('T40','T48','T-point-shift-learned-density') or g.startswith('RZ'):n=m(r'n_folds=(\d+)')
 if g=='C03':
  assert 'five-fold outer' in t;n=5
 if g=='C05':
  file='ctmle_oat_per_arm_properties'
  return number(file,r'n_folds=(\d+)'),number(file,r'repeats = (\d+) if') if 'repeated' in id else 1,'source'
 if g=='C06':return src('canonical_ctmle_oat_per_arm_strata_missing',r'n_folds=(\d+)')
 if g=='C10':return src('canonical_ctmle_derivative',r'n_folds=(\d+)')
 if id=='C11.repeated':b=d['repeats_by_group']['repeats']
 if g=='T35':n=n['point_crossfit']
 if g=='G43':n=n['longitudinal_dropout_folds_5' if id.endswith('cross_fitted') else 'longitudinal_folds_5']
 if g=='AI' and isinstance(n,dict):n=n['m' if id=='AI.points_three_arm' else 'default']
 if g in ('T49','T50','T54'):
  if id=='T49.weighted':n=m(r'(\d+) outer folds')
  elif id.endswith('intermediate'):return src('projection_evidence',r'CDE_FOLDS = (\d+)')
  else:
   if id.endswith('repeats'):b=m(r'repeats=(\d+)')
   return int(re.search(r'n_folds: int = (\d+)',Path('src/cleverly/estimators/tmle.py').read_text(encoding='utf8')).group(1)),b,'default'
 if g in ('T53','T55','T56'):n=m(r'(\d+) folds')
 if g=='T59':n=min(d['cells'][x.split('/')[1].split('__')[0]]['folds'] for x in c)
 if g=='G10':n=n['mtp_continuous_crossfit']
 if id=='G12.nodes4':return src('canonical_full_refit_bootstrap',r'"folds": ([2-9])')
 if g in ('G37','G38'):n=d['scenario_folds']['repeated_folds_5']
 if g=='G23':n=n['sdr_end_of_study_crossfit']
 if g in ('G24','G25','G26'):return src('canonical_longitudinal_sdr',r'N_FOLDS = (\d+)')
 if g=='G33':return src('longitudinal_incremental_properties',r'N_FOLDS = (\d+)')
 if g=='G34':return src('longitudinal_incremental_dropout_properties',r'N_FOLDS = (\d+)')
 if g=='G42':
  if s.endswith('repeated'):
   x=d['subject' if 'repeated' in id else 'five_fold_arm']; n=x['n_folds'];b=x['repeats']
  else:n=n['default']
 if g=='G39':return src(s.replace('-','_')+'_properties',r'CROSSFIT_FOLDS = (\d+)')
 if g=='G41':
  if s.endswith('extensions'):
   file='canonical_mtp_tuning_extensions'
   return number(file,r'FOLDS = (\d+)'),number(file,r'"repeats", (\d+)') if 'repeated' in id else 1,'source'
  return src('mtp_tuning_properties',r'FOLDS = (\d+)')
 if g=='G46':n=n[id.split('.')[-1]]
 if g in ('G48','G49'):
  assert 'two outer folds' in t;n=2
 if g=='G50':return src('survival_ctmle',r'"n_folds": (\d+)')
 if g=='G61':n=d['fits']['gaussian_crossfit'][-1]
 if g=='G63':
  n=d['fits']['crossfit'];n=n[-1] if isinstance(n,list) else n
 if g=='G64':n=d['ltmle_folds']
 if g in ('G56','G65'):n=n['stacked']
 if id=='G66.pre_node_censoring.two_nodes':n=m(r'LEARNED_FOLDS=(\d+)')
 return n,b,'manifest'
from collections import Counter
counts=Counter()
for id,(v,b,sl,c,a) in rows.items():
 try:
  n,r,mode=count(id,sl,c)
  cells=set().union(*(tokens(s) for s in sl))
  hits=[x for x in c if any(x.split('/')[-1] in t for t in cells)]
  counts[mode]+=1
  print(id,v,b,n,r,mode,'OK' if (n,r)==(v,b) else 'DIFF',str(len(hits))+'/'+str(len(c)),'' if hits else c[:1])
 except Exception as e:print('ERROR',id,str(e))
print(counts,len(dirs))
