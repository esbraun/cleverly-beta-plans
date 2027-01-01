"""Walk memory and time at 40,000 rows and two causes, main against the guard."""
from guard import *
import tracemalloc
from time import process_time
d=L.frame(40000,1,causes=2)
for nm,w in (('main',h.walk_curve),('guard',fixed)):
    def m(*a,**k):
        tracemalloc.start(); t=process_time(); r=w(*a,**k)
        print(nm,'peak MB %.1f CPU %.1f steps %d'%(tracemalloc.get_traced_memory()[1]/1e6,process_time()-t,r[1].n_iter)); tracemalloc.stop(); return r
    with patch.object(h,'walk_curve',m): run(d,0,step_size=.05)
