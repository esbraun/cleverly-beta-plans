from common import *
import common as c
import pytest, test_score_units as draft
def t15():
 svd=np.linalg.svd
 for name,scale in [('split',s) for s in scales]+[('level','difference')]:
  split=name=='split'
  with pytest.MonkeyPatch.context() as m:
   call=draft.near(name,draft.RIGHT if split else LogisticRegression(),1200 if split else 4000,2 if split else 0,scale,m)
   rows=[]
   for j in range(11):
    rng=np.random.default_rng(9900+j)
    def jitter(x,*a,**k):
     if j and x.shape in [(1200,3),(2400,8),(4000,3)]:
      x=x+np.spacing(x)*rng.integers(-4,5,x.shape)
     return svd(x,*a,**k)
    m.setattr(np.linalg,'svd',jitter)
    def gate(*a):
     c.met=metrics(*a)
     return (c.met[1]<=1 if split else True) if mutant else orig(*a)
    m.setattr(ec,'_pair_holds',gate)
    m.setattr(ec,'_PAIR_OUTSIDE_BOUND',.01 if split else np.inf)
    for mutant in [False,True]:
     try: a=call(1e-11 if split else 1e-10); refused=False
     except ec.DataError as x:
      assert 'too close' in str(x)
      refused=True
     if not mutant: assert refused
     else: assert not refused
    delta,eq=c.met
    e=last(call(1e-6))
    if split:
     f=last(call(1e-8))
     rows.append([delta,eq,abs(f.psi*100/e.psi-1),abs(f.std_error*100/e.std_error-1)])
    else: rows.append([delta,eq])
   print(name,scale,'native',rows[0],'minmax',np.min(rows,0),np.max(rows,0))
def singles():
 rows=[]
 for right in (True,False):
  for i in range(841,846):
   run,w,b,s=setup(i,right=right)
   z=s+1e-11*(2*b-1)
   for scale in scales:
    def one():
     return np.array([[e.psi,e.plugin_std_error] for score in (s,z) for _,_,e in run(scale,score).rows()])
    v=one()
    if not BASE:
     try: run(scale,s,z); raise AssertionError
     except ec.DataError as x: assert 'assess each without compare=' in str(x)
     assert np.array_equal(v,one())
     ec._pair_holds=lambda *a: True
     a=run(scale,s,z)
     ec._pair_holds=observe
     pair=np.array([[e.psi,e.plugin_std_error] for _,_,e in a.rows()[:6]])
     rows.append([v,pair])
    else: rows.append(v)
 if BASE: np.save('scratch/solo.npy',rows)
 else:
  v,pair=np.array(rows).transpose(1,0,2,3)
  for ref in [np.load('scratch/solo.npy'),pair]:
   print('max move point/se, se/se',np.max(abs(v-ref)/v[:,:,1:],axis=(0,1)))
if not BASE:t15()
singles()
