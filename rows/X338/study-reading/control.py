from tests.unit import test_msm_cumulative_bound_design as t
s,p,l,r=t.study,t.pilot,t.law,t.properties
import numpy as np,pandas as pd
from unittest.mock import patch
from pathlib import Path
from tempfile import mkdtemp
from collections import Counter
from scipy.special import expit
from scipy.stats import binom
from itertools import product
def test(label,fn):
 try: print(label,fn())
 except Exception as e: print(label,type(e).__name__,'' if isinstance(e,OSError) else str(e)[:100])
print('shard coverage',Counter(b for i in range(1,9) for b in p.blocks(p.STREAMS,(i,8)))==Counter(p.blocks(p.STREAMS)))
print('shard sizes', [len(p.blocks(p.STREAMS,(i,8))) for i in range(1,9)])
print('declared C4 sizes',[sum(i*28//16000==j for i in range(16000)) for j in range(28)])
print('budget zero first',r.payloads(0)[0])
def decision(x,f=None):
 d=p.decisions(x,f)
 return d[['stream','draws','decision','predictive']].round(8).values.tolist()
x=t._rows('C4',6000,1,**t.GOOD['C4'])
y=t._rows('S1',6000,1,**t.GOOD['S1'])
with patch.object(p,'STREAMS',('C4','S1')):
 z=pd.concat([x,y])
 test('good',lambda:decision(z))
 test('missing stream',lambda:decision(x))
 test('missing pair',lambda:decision(z[z.replicate!=1]))
 test('phase',lambda:decision(z.assign(phase=2)))
 test('id shift',lambda:decision(z.assign(replicate=z.replicate+50)))
 test('renamed C5',lambda:decision(pd.concat([t._rows('C5',6000,1,caught=1,reference=.9441,hit_caught=.8602).assign(stream='C4',truth=l.truth('C5')['dose']),y])))
 test('risk',lambda:decision(t._swap(z,'C4',reference=.935)))
 f=pd.DataFrame([dict(stream='C4',replicate=0,error='raised')])
 test('failed',lambda:decision(pd.concat([x[x.replicate!=0],y]),f))
 test('bad failure id',lambda:decision(z,f.assign(stream='unknown')))
 test('all failed C4',lambda:decision(y,pd.DataFrame(dict(stream='C4',replicate=range(6000)))))
 test('missing coverage',lambda:decision(pd.concat([x,y.assign(covered=np.nan)])))
 test('one shown miss',lambda:decision(t._swap(z,'C4',caught=5999/6000,hit=0)))
 for h in (5700,next(i for i in range(5600,5800) if i/6000-(i-180)/6000>.03)):
  v=x.copy()
  v['covered']=(v.replicate < np.where(v.arm=='open',h,h-180)).astype(int)
  print('exact .03',h,h-180,h/6000-(h-180)/6000,decision(pd.concat([v,y])))
out=Path(mkdtemp(dir='scratch'))
(out/'blocks').mkdir()
b=('C4',0,8)
calls=[]
def fake(key,i,phase):
 calls.append(i)
 if i<6: raise ValueError('failure')
 return i
def fake_rows(i,sec):
 return x[x.replicate==i].to_dict('records')
with patch.object(s,'pair',fake),patch.object(s,'arm_rows',fake_rows):
 p._fit(b,out)
 p._fit(b,out)
 d,f=p.read(out,[b])
 print('calls',calls,'failed',len(f),'kept',len(d)//2)
 file=p._path(b,out)
 test('repeat read',lambda:len(p.read(out,[b,b])[0]))
 d.assign(phase=2,stream='C5',code='foreign').to_parquet(file)
 test('read foreign block',lambda:p.read(out,[b])[0].iloc[0][['phase','stream','code']].tolist())
 file.with_suffix('.failures.json').unlink()
 p._fit(b,out)
 test('missing sidecar',lambda:p.read(out,[b]))
 with patch.object(p,'_code',lambda:'changed'):print('changed path',file!=p._path(b,out))
 calls.clear()
 def interrupted(key,i,phase):
  calls.append(i)
  if i==2: raise KeyboardInterrupt
  return i
 b2=('C4',0,3)
 try:
  with patch.object(s,'pair',interrupted):p._fit(b2,out)
 except KeyboardInterrupt:print('interrupt',calls,'checkpoint',p._path(b2,out).exists())
 p._fit(b2,out)
 print('after resume',calls)
print('pilot joint',p._joint(pd.DataFrame({'plug_in':[.94,.94],'predictive':[.96,.96]})))
print('NaN joint',p._joint(pd.DataFrame({'plug_in':[np.nan],'predictive':[1]})))
print('signed mean stored', 'mean' in s.RECORD_COLUMNS, 'table',s.reading_table(x).columns.tolist())
print('I8 with unknown truth',s.truth_of('I8','blip_projection[A1:W]'))
print('80 vs 160',max(abs(v-l.truth(k)[term]) for k in l.STREAMS for term,v in l.truth(k,80).items()))
grid=np.arange(-9,9,.025)
mass=np.exp(-grid**2/2);mass/=mass.sum()
def truth(key):
 if key=='Mix':return .012*2
 if key in ('C8','I8','C9','O','Rare'):w,m=grid,mass
 else:w,m=np.array([-1.,0.,1.]),np.ones(3)/3
 v=0
 if key=='C9':v,w=grid[:,None],grid[None,:];m=mass[:,None]*mass[None,:]
 def mu(a,b,z=0):
  q=expit(-.2+.6*w+.8*a)
  h=-.5+.4*a+.5*b
  if key=='C9':h=h+.5*w+.3*v
  elif key in ('C8','I8'):h=h+.7*w+.8*b*w+.8*(b-.5)*w*w
  elif key in l.BLIP:h=h+.5*w+.6*b*w
  else:h=h+.7*w+.3*z
  return (1-q)*expit(h)+q*expit(h+.6)
 if key in l.BLIP:
  d=sum(mu(a,1)-mu(a,0) for a in (0,1))/2
  return (m*d).sum() if key=='E2' else (m*w*d).sum()/(m*w*w).sum()
 if key in l.STRAT:
  z=int(l.TERMS[key].endswith('S1'))
  return (m*(mu(0,0,z) if l.TERMS[key]=='S1' else mu(1,1,z)-mu(0,0,z))).sum()
 if key=='C9':return (m*v*(mu(1,1)-mu(0,0))).sum()
 if key in ('O','Rare'):return (m*(mu(1,1)-mu(0,0))).sum()
 def F(a,b):return (m*(.8*mu(a,b)+.2*mu(a,b,1))).sum()
 return F(0,0) if key=='C4' else F(0,1) if key=='S4' else (F(1,1)-F(0,0))/2
for k in l.STREAMS:
 val=truth(k)
 print(k,round(val,10),'delta',val-l.truth(k)[l.TERMS[k]])


