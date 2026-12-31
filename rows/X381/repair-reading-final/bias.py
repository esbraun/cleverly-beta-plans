from common import *
j=80
s,a,b,r=np.tile(np.indices((2,2,2,2)).reshape(4,-1),j).astype(float)
b=(2*b-1)*(1-s)
y=.5+.15*(2*a-1)*b+(2*r-1)*np.where(s,.00005,.05)
d=pd.DataFrame(dict(Y=y,A=a,W=b,S=s,psu=np.arange(len(s))//16,wt=1.))
raw=ec._pair_lost
source=inspect.getsource(raw)
ns=vars(ec).copy()
exec(source.replace('if own <=','if False and outside <=').replace('    return outside, missed','    print("own/missed",own,missed);return outside, missed'),ns)
def spy(*args):
 v=raw(*args)
 if tree=='tmle' and v[1]!=float('inf'): print('unmasked',ns['_pair_lost'](*args))
 print('actual',v)
 return v
ec._pair_lost=spy
for scale in SCALES:
 for shift in [1e-11,0.]:
  d.loc[9,'Y']=y[9]+shift
  g=(1+1e-11)-1
  z=s*(1+g)+g*5.3e-13*b
  for direct in ([False,True] if tree=='tmle' else [False]):
   print(scale,shift,direct)
   with pytest.MonkeyPatch.context() as m:
    if direct:
     # gap/g - S, scaled to unit amplitude, equals b
     f,h=ec._difference_columns,ec._log_ratio_numerators
     m.setattr(ec,'_difference_columns',lambda x:np.column_stack([f(x),b]))
     def aug(*x):
      t,u=h(*x)
      return np.column_stack([t,-b]),np.column_stack([u,b])
     m.setattr(ec,'_log_ratio_numerators',aug)
    try:
     q=assess(d.assign(Z=z),scale,cluster='psu',q_bounds=(0.,1.))
     p=q[key];print(q.status,q.span['rank'],p.psi,p.plugin_std_error)
    except Exception as e:print(type(e).__name__,str(e)[:155])

