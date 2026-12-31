from common import *
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
print('shards', [len(p.blocks(p.STREAMS,(i,8))) for i in range(1,9)],Counter(b for i in range(1,9) for b in p.blocks(p.STREAMS,(i,8)))==Counter(p.blocks(p.STREAMS)))
with pytest.MonkeyPatch.context() as m:
 d=temp()
 calls=t.given_fits.__wrapped__(m,d)
 t.test_a_block_counts_once_its_record_matches(m,d,calls)
 print('interrupt, wrong digest, foreign passed',calls)
with pytest.MonkeyPatch.context() as m:
 d=temp()
 t.test_a_block_whose_every_fit_raised_is_read(d,t.given_fits.__wrapped__(m,d))
 print('failed block plus success OK')
 probe('failed block alone',lambda:p.read(d,[('C5',1,2)])[1].shape)
for what,limits in [('time',dict(hours=0)),('cpu',dict(cpu_hours=0)),('memory',dict(memory=.5)),('failures',dict(failures=0))]:
 with pytest.MonkeyPatch.context() as m:
  d=temp()
  calls=t.given_fits.__wrapped__(m,d)
  m.setattr(p,'ProcessPoolExecutor',ThreadPoolExecutor)
  chosen=[('C5',i,i+2) for i in range(0,6,2)]
  for lim in [p.Limits(**limits),p.Limits(**limits),p.Limits()]:
   print(what,repr(p.fit(d,chosen,1,lim)),list(calls))
  print('read failures',p.read(d,chosen)[1].replicate.tolist())
with pytest.MonkeyPatch.context() as m:
 d=temp()
 calls=t.given_fits.__wrapped__(m,d)
 m.setattr(p,'ProcessPoolExecutor',ThreadPoolExecutor)
 def failed(k,i,ph):
  calls.append(i)
  if i<6: raise ValueError('failure')
  return i
 m.setattr(s,'pair',failed)
 b=('C5',0,50)
 m.setattr(p,'blocks',lambda *a:[b])
 m.setattr(p,'STREAMS',('C5',))
 m.setattr(s,'draws',lambda *a:50)
 for j in range(2):
  print('6 failures final shard exit',p.main(['--output',str(d),'--jobs','1','--shard','1/8']),len(calls))
 with contextlib.redirect_stdout(io.StringIO()):
  rc=p.main(['--output',str(d),'--collect'])
 print('collect',rc,'calls',len(calls),pd.read_csv(d/'decisions.csv')[['draws','failures','decision']].values.tolist())
 print('gate denominators',pd.read_csv(d/'gates.csv').eligible.tolist())
 # failure metadata damaged but digest matches parquet
 path=p._path(b,d).with_suffix('.json')
 meta=json.loads(path.read_text())
 meta['failures']=[]
 path.write_text(json.dumps(meta))
 print('erased failures shard',repr(p.fit(d,[b],1)))
 probe('erased failures read',lambda:p.read(d,[b]))
with pytest.MonkeyPatch.context() as m:
 d=temp()
 calls=t.given_fits.__wrapped__(m,d)
 m.setattr(p,'ProcessPoolExecutor',ThreadPoolExecutor)
 b=('C5',0,2)
 rec=p._fit(b,d)
 path=p._path(b,d).with_suffix('.json')
 rec.update(cpu=21*3600,memory=13,elapsed=60)
 path.write_text(json.dumps(rec))
 print('resume exactly 21h and previous 13GB',repr(p.fit(d,[b,('C5',2,4),('C5',4,6)],1)),calls)
with pytest.MonkeyPatch.context() as m:
 d=temp()
 calls=t.given_fits.__wrapped__(m,d)
 b=('C5',0,3)
 original=Path.replace
 def interrupt(self,target):
  if target.suffix=='.json': raise KeyboardInterrupt
  return original(self,target)
 with patch.object(Path,'replace',interrupt):
  try: p._fit(b,d)
  except KeyboardInterrupt: pass
 print('before record',list(calls),p._record(b,d))
 p._fit(b,d)
 print('resumed',list(calls))
 p._fit(b,d)
 print('after record',list(calls),p.read(d,[b])[1].replicate.tolist())
