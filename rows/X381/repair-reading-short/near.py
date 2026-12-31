from common import *
raw=ec._pair_lost
def spy(*x):
 def capture(f,event,v):
  if event=='return' and f.f_code is raw.__code__:
   print('SE/eps',f.f_locals['own']/np.finfo(float).eps,'loss',v,end=' ')
 sys.setprofile(capture)
 try:return raw(*x)
 finally:sys.setprofile(None)
ec._pair_lost=spy
s,a,b,r=balanced(40)
for shift in (1.10e-13,1.12e-13,1.15e-13):
 d=pd.DataFrame(dict(Y=.5+.05*r,A=a,W=b,S=s,Z=-s,psu=np.arange(s.size)//16))
 d.loc[9,'Y']+=shift
 print(shift,end=' ')
 try:
  q=assess(d,cluster='psu',q_bounds=(0.,1.))
  print(q.status,q[key].psi,q[key].plugin_std_error)
 except Exception as e:print(type(e).__name__,str(e)[:90])

