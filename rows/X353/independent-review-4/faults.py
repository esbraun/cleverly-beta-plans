from pathlib import Path
import json,sys,shutil,pandas as pd
sys.path.append('plans/rows/X353/probes/floors')
import measure_six as m
r=Path('scratch/read')
u=r/'union'
key=('k2_l2_censored_end','equal40',5)
label=m.S.key_label(key)
folder=Path('scratch/trial')
src=u/'keys'/label
here=folder/'keys'/label
table=pd.read_csv(u/'gates.csv')
code=json.loads((r/'run.json').read_text())
def copy():
 if here.exists(): shutil.rmtree(here)
 shutil.copytree(src,here)
 return json.loads((here/'seal.json').read_text())
def reject(name,fn):
 try: fn()
 except ValueError as e: print(name,'refused',str(e).split(':')[-1][:100])
 else: raise AssertionError(name)
def read(): m.looks_of(folder,table,key,code)
seal=copy()
read()
p=here/'property-moments.parquet'
mom=pd.read_parquet(p)
mom=mom[mom.block<=1].groupby("cell",as_index=False)[["present","rid1","rid2"]].sum(); row=mom[mom.present==1000].iloc[0]
fit=row.cell.split('-')[0]
ids=list(range(1000))
def check(ii,lost=[]):
 m.check_draws(pd.DataFrame(dict(cell=row.cell+'__t_reference',replicate=ii)),lost,[fit],0,1000)
check(ids)
swap={100:101,104:102,105:106}
ii=[swap.get(i,i) for i in ids]
assert [len(ii),sum(ii),sum(i*i for i in ii)]==[row.present,row.rid1,row.rid2]
reject('same moments',lambda:check(ii))
e=row.cell.split('-',2)[2].split('__')[0]
loss=lambda i,est: dict(fit=fit,replicate=i,estimand=est)
check(ids[2:],[loss(0,''),loss(1,e)])
check([],[loss(i,'') for i in ids])
reject('omission',lambda:check(ids[1:]))
reject('double',lambda:check(ids,[loss(0,e)]))
reject('frozen',lambda:m.read(type('A',(),dict(frozen=True))))
seal['draws'][fit].pop(1)
m.write(here/'seal.json',seal)
reject('missing range',read)
copy()
other=r/'pilot'/label/p.name
shutil.copyfile(other,p)
reject('other stream',read)
class Stop(Exception):pass
cp=folder/'scratch'/label
def stop(*args,**kw):
 assert not (cp/'slice-000000.parquet').exists() and not (here/'seal.partial').exists()
 assert kw['first']==0
 raise Stop
m.S.key_rows=stop
for mode in ['checkpoint','partial','truncated final']:
 copy()
 seal=here/'seal.json'
 seal.unlink()
 if mode=='checkpoint':
  cp.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(other,cp/'slice-000000.parquet')
  (cp/'slice-000000.json').write_text('{}')
 else: (here/('seal.partial' if mode=='partial' else 'seal.json')).write_text('{"sta')
 reject(mode,read)
 try:m._property_key(key,table,folder,code)
 except Stop:print(mode,'restart at 0')
 except json.JSONDecodeError:print(mode,'malformed final refused on restart')
 else:raise AssertionError(mode)
