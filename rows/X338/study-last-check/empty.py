from common import *
with patch.object(p,'STREAMS',('C4',)),patch.object(s,'pair',side_effect=AssertionError('unexpected fit')) as spy:
 for path in Path('scratch').glob('*/decisions.csv'):
  x=pd.read_csv(path)
  if x.iloc[-1]['draws']!=0: continue
  d=path.parent
  with contextlib.redirect_stdout(io.StringIO()):
   rc=p.main(['--output',str(d),'--collect'])
  print('exit',rc,'fits',spy.call_count)
  print(pd.read_csv(path)[['stream','draws','failures','predictive','decision']].to_string(index=False))
  print('headers',[(y.name,y.read_text().splitlines()[0]) for y in sorted(d.glob('*.csv'))])
  assert rc==1 and spy.call_count==0
  break
 else: raise AssertionError('missing fixture')
