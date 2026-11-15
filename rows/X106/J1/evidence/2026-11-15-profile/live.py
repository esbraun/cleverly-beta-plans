import sys, gc, numpy as np
n=int(sys.argv[1]); sys.argv=['x','--n',str(n)]
import cleverly.longitudinal.collaborative as m
import cleverly.longitudinal.hazard as hz
st={'maxpos':0,'maxstate':0,'calls':0}
orig=m._HazardSelector.position
def pos(self,*a,**k):
    r=orig(self,*a,**k); st['calls']+=1
    if st['calls']%5==0:
        objs=gc.get_objects()
        npos=sum(type(o) is m._Position for o in objs); nst=sum(type(o) is hz.HazardState for o in objs)
        ncand=sum(type(o) is m.Candidate for o in objs)
        if npos>st['maxpos']: st['maxpos']=npos
        if nst>st['maxstate']: st['maxstate']=nst; st['cand']=ncand; st['pos_at']=npos
    return r
m._HazardSelector.position=pos
exec(open('/tmp/claude-0/j1/probe.py').read())
print(st)
