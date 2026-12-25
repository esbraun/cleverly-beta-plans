import re,glob,sys
sys.path.insert(0,'.')
from tests.unit.test_survival_ctmle_memory_guard import RECORDS,_predict
from cleverly.longitudinal._memory_guard import MARGIN
P='/home/user/cleverly-beta-plans/rows/X140/guard/out/'
names={ # record order -> file
}
got=[]
for f in glob.glob(P+'*.out'):
    t=open(f).read(); g=lambda k:re.search(rf'\b{k}=(\S+)',t)
    kind='rss' if 'start=' in t else 'traced'
    got.append(dict(f=f.split('/')[-1],n=int(g('n')[1]),T=int(g('T')[1]),w=int(g('w')[1]),a=int(g('arms')[1]),H=int(g('H')[1]),F=int(g('folds')[1]),p=g('pooling')[1]=='pooled',s=int(g('stack_rows')[1]),peak=float(re.search(r'above=([\d.]+)MB',t)[1])*1e6,kind=kind))
rat=[]
for r in got:
    pr=_predict(n=r['n'],n_times=r['T'],width=r['w'],plans=r['a'],horizons=r['H'],folds=r['F'],pooled=r['p'],stack_rows=r['s']).predicted
    rat.append((pr/r['peak'],r['f'],r['kind']))
for x in sorted(rat): print('%.3f draw %.3f'%(x[0],x[0]/MARGIN),*x[1:])
