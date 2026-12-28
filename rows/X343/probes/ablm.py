import sim,laws,surv,oth
V={'final':{},'nogap':dict(GAP=0.),'tie1':dict(TIE=1.),'nocap':dict(CAPE=False), 'z0':dict(Z=0.),'z2':dict(Z=2.),'nonet':dict(NET=False),'nobound':dict(BOUND=False)}
_s=sim.share2
def multi(blocks,rep):
    blocks=list(blocks); out=[]; keep=sim.CUTS; sim.CUTS=(.8,.9)
    for k,o in V.items():
        old={q:getattr(sim,q) for q in o}; [setattr(sim,q,w) for q,w in o.items()]
        out.append(_s(blocks,rep)[1]); [setattr(sim,q,w) for q,w in old.items()]
    sim.CUTS=keep
    return out
def run(l,s):
    sim.share2=multi; sim.CUTS=tuple(range(len(V)))
    return oth.hazone(l[4:],s) if l.startswith('haz-') else surv.one(l,s) if l.startswith('lt-') else laws.law(l,s)
