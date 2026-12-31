from common import *
import hashlib
def collect(tag,x,k,failed=()):
 d=temp()
 (d/'blocks').mkdir()
 with patch.object(p,'STREAMS',(k,)),patch.object(s,'pair',side_effect=AssertionError('unexpected fit')):
  for b in p.blocks((k,)):
   _,start,end=b
   path=p._path(b,d)
   part=x[x.replicate.between(start,end-1)&~x.replicate.isin(failed)]
   part.assign(detail='{}').to_parquet(path,compression='zstd')
   path.with_suffix('.json').write_text(json.dumps(dict(block=b,code=p._code(),rows=hashlib.sha256(path.read_bytes()).hexdigest(),cpu=1,elapsed=1,memory=1,worker=1,failures=[dict(stream=k,replicate=i,error='failure') for i in failed if start<=i<end])))
  with contextlib.redirect_stdout(io.StringIO()):
   rc=p.main(['--output',str(d),'--collect'])
  print(tag,'exit',rc,'fits',s.pair.call_count,pd.read_csv(d/'decisions.csv')[['draws','failures','decision']].values.tolist(),pd.read_csv(d/'terms.csv').draws.tolist())
x=t._rows('O',16000,1,**t.GOOD['O'])
mask=(x.arm=='bounded')&(x.replicate<320)
def loss(v):
 d=json.loads(v);d['msm_regimen[W]']='101111000'
 return json.dumps(d)
collect('clean',x,'O')
x.loc[mask,'terms']=x.loc[mask,'terms'].map(loss)
collect('loss',x,'O')
x.loc[mask,'terms']=np.nan
probe('blank losses',lambda:collect('blank losses',x,'O'))
y=t._rows('C4',6000,1,**t.GOOD['C4'])
collect('failure',y,'C4',[7])
collect('one whole failed block',y,'C4',list(range(50)))
probe('no successes',lambda:collect('all failed',y,'C4',list(range(6000))))
z=t._rows('C4',6000,1,caught=5998/6000,reference=.95,hit_caught=.80,hit=1)
z.loc[(z.arm=='bounded')&(z.shown==1),'psi']=z.truth[0]
probe('equal estimates',lambda:collect('tie',z,'C4'))

