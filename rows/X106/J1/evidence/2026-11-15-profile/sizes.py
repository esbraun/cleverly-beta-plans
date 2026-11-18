import sys, numpy as np
sys.argv=['x','--n',sys.argv[1]]
import cleverly.longitudinal.collaborative as m
cap={}
orig=m.run_selection
def spy(sel,h):
    cap['sel']=sel; return orig(sel,h)
m.run_selection=spy
calls={'pos':0}
op=m._HazardSelector.position
def pos(self,*a,**k):
    calls['pos']+=1; return op(self,*a,**k)
m._HazardSelector.position=pos
exec(open('/tmp/claude-0/j1/probe.py').read())
mech=cap['sel'].mechanisms
def nb(x):
    if isinstance(x,np.ndarray): return x.nbytes
    if isinstance(x,(tuple,list)): return sum(nb(i) for i in x)
    return 0
print('positions',calls)
print('g1',len(mech._g1),sum(nb(v.probabilities) for v in mech._g1.values())/2**20)
print('g2',len(mech._g2),sum(nb(v.retention) for v in mech._g2.values())/2**20)
print('pairs',len(mech._pairs),sum(nb(v.unbounded)+nb(v.cumulative) for v in mech._pairs.values())/2**20)
