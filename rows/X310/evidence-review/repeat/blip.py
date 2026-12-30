import json,sys,numpy as np,pyarrow.parquet as pq,pyarrow.compute as pc
from pathlib import Path
p=Path('tests/canonical/two_fold/round-1')
j=json.loads((Path(sys.argv[1])/'blip-present-se.json').read_text())
c=json.loads((p/'reading.json').read_text())['cells']['blip:cs']
def read(part,cols):
 f=pq.ParquetFile(p/('rows/blip-cs-'+part+'.parquet'))
 for b in f.iter_batches(4096,columns=['draw','stream',*cols],use_threads=False):
  z=b.filter(pc.and_(pc.equal(b['stream'],'gated'),pc.less(b['draw'],3500)))
  if z.num_rows:yield z.to_pydict()
names=c['estimands']
truth={}
for t in read('draws',['estimand','truth']):truth.update(zip(t['estimand'],t['truth']))
z={v:np.full((3500,5 if v==2 else 1,5),np.nan) for v in (2,5,10)}
for t in read('estimates',['folds','split','estimand','psi','se']):
 for i,k,s,n,a,e in zip(t['draw'],t['folds'],t['split'],t['estimand'],t['psi'],t['se']):
  if e:z[k][i,s,names.index(n)]=(a-truth[n])/e
for k in (2,5,10):
 se=j['standard_errors'][str(k)]
 print('folds',k,'slots',(se['shown']+se['withheld'])//5,'finite',se['shown'],[np.isfinite(z[k][:n]).sum().item() for n in [3000,3500]])
 if k==10:continue
 d=j['by_folds'][str(k)]
 a,b,h=map(lambda key:np.array(d[key]),('stored','present','change_se'))
 print('stored',a)
 for n in [3000,3500]:
  l,r=z[k][:n],z[10][:n]
  ok=np.isfinite(l).any(1)&np.isfinite(r).any(1)
  def var(x):
   def mean(q):return np.nanmean(np.where(ok,np.nanmean(q,1),np.nan),0)
   return mean(x*x)-mean(x)**2
  print(n,'log variance',np.log(var(l)/var(r)).round(5),'log SD',(.5*np.log(var(l)/var(r))).round(5))
 print('change assuming log SD', (np.exp(2*b)-np.exp(2*a)).round(5))
 print('upper', (np.exp(2*(b+1.645*h))-np.exp(2*a)).round(5))
print('draws',j['draws'],'expected',j['draws']*7,'actual',j['standard_errors']['fits_over_10_medians'])
