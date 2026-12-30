from pathlib import Path
import pandas as pd, numpy as np
from scipy.special import betaincc,betainc
r=Path('scratch/read')
canon=Path('tmle/tests/canonical/few_cluster_longitudinal_designs')
f=Path('plans/rows/X353/probes/floors')
a,b='k1_l2_none_end','k2_l2_censored_end'
families={a:'ltmle_in_sample',b:'ltmle_cross_fitted'}
lad={a:[*range(6,21),30,39],b:[*range(4,21),30,39]}
sizes=['equal40','unequal40']
means=['ey_regimen[always]','ey_regimen[never]']
kinds=[['ate_regimen[always vs never]'],means,[f'ate_regimen[{u} vs {v}]' for u in ['adverse','rule'] for v in ['always','never']],['ey_regimen[rule]','ey_regimen[adverse]']]
def cell(d,s,j,m,e):
 return f'{families[d]}_{m}-{d}-{e}__{s}__j{j}'
def parse(c):
 head,s,j=c.split('__')
 fit,d,e=head.split('-',2)
 return d,s,int(j[1:]),fit.split('_')[-1],e
def kurt(v):
 x,y,z,w=[v['pd'+str(i)]/v['np'] for i in range(1,5)]
 return (w-4*x*z+6*x*x*y-3*x**4)/(y-x*x)**2
def fresh():
 data={}
 for stream in ['pilot','step']:
  for p in (r/stream).glob('*/property-moments.parquet'):
   t=pd.read_parquet(p)
   for c,g in t.groupby('cell'):
    d,s,j,m,e=parse(c)
    if stream=='step':s+='_step'
    v=g.sum(numeric_only=True)
    data[d,s,j,m,e]=(v.qi1/v.qc1,400-v.present+v.withheld,kurt(v)>20 or g.scmax.max()*v['np']/v.ps1>10,v.hits__t_reference,400-v.present)
 return data
def old():
 t=pd.read_csv(canon/'pilot-cells.csv.gz',low_memory=False)
 return {parse(x.estimate_cell):(x.paired_ratio,x.lost+x.withheld,x.se_kurtosis>20 or x.se_spread>10,x.hits,x.lost) for x in t.itertuples() if families.get(x.design)==x.family}
def derive(data):
 gates={}
 for d in [a,b]:
  for kind,es in enumerate(kinds[:2] if d==a else kinds):
   if kind>=2:
    prob=max(betaincc(v[1]+.5,400.5-v[1],.01) for (dd,s,j,m,e),v in data.items() if dd==d and j==39 and s in sizes and e in es and 'adverse' in e)
    print('adverse',kind,prob)
    assert prob<.9
   for s in sizes:
    for law in [s,s+'_step']:
     licensed=[]
     for e in es:
      vals=[data[d,law,j,m,e] for j in lad[d] for m in ['known','estimated']]
      worst=max(x[0] for x in vals)
      if worst<=.70:licensed.append(e)
      if law!=s:print(law,e,round(worst,6),worst<=.70)
      if law!=s and e not in licensed:continue
      top=max([lad[d].index(j) for (dd,ss,j,m,ee),v in data.items() if dd==d and ee==e and ss.endswith('_step')==law.endswith('_step') and v[2]] or [-10])
      for i,j in enumerate(lad[d]):
       if j<([6,12][kind] if d==a else 5):continue
       for m in ['known','estimated']:
        gates[cell(d,law,j,m,e)]=(e in licensed,i<=top+2)
     if licensed or law!=s:break
     for (dd,ss,j,m,e),v in data.items():
      if dd==d and ss in sizes and j==39 and e in es:
       assert max(betainc(.5+v[3],400.5-v[3],.9),betaincc(.5+v[4],400.5-v[4],.01))<.95
 print(len(gates),len({parse(c)[:3] for c in gates}))
 return gates
if __name__=='__main__':
 o,n=derive(old()),derive(fresh())
 both={c:tuple(any(flags) for flags in zip(o.get(c,(False,False)),n.get(c,(False,False)))) for c in o.keys()|n.keys()}
 def extract(t):
  return {f'{x.fit}-{x.design}-{x.estimand}__{x.sizes}__j{x.clusters}':(x.licensed,x.heavy) for x in t.itertuples() if x.gated}
 committed=extract(pd.read_csv(canon/'pilot-gates.csv.gz',low_memory=False))
 assert all(committed[c]==v for c,v in o.items())
 t=pd.read_csv(r/'union/gates.csv')
 actual=extract(t[~t.deferred])
 csv=pd.read_csv(f/'six-cells.csv')
 print('union',len(both),'missing',len(both.keys()-set(csv.cell)),'extra',len(set(csv.cell)-both.keys()),'flag differences',sum(actual.get(c)!=v for c,v in both.items()))
 print('extras flags',[(c,actual.get(c),v) for c,v in both.items() if actual.get(c)!=v][:4])
 print('additional keys',len({parse(c)[:3] for c in n}-{parse(c)[:3] for c in o}))
 assert len(csv)==len(both) and set(csv.cell)==both.keys()
 pd.DataFrame.from_dict(both,orient='index',columns=['licensed','heavy']).sort_index().to_csv('scratch/flags.csv')
 assert both==actual
