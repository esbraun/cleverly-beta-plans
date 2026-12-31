from common import *
raw=ec._pair_lost
def spy(*args):
 def capture(f,event,v):
  if event=='return' and f.f_code is raw.__code__:
   print('SE/eps %.9g'% (f.f_locals['own']/np.finfo(float).eps),'loss',v,end=' ')
 sys.setprofile(capture)
 try:return raw(*args)
 finally:sys.setprofile(None)
ec._pair_lost=spy
for name in ('sign','above','edge','ties','supported','missing','target'):
 print(name)
 runpy.run_path('scratch/'+name+'.py',run_name='__main__')
