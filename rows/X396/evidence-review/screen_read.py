import json,glob,sys,collections,numpy as np
g=collections.defaultdict(list)
for f in glob.glob("s_*.txt"):
    for l in open(f): r=json.loads(l); g[r['j'],r['thin'],r['k'][:22]].append(r)
for k,v in sorted(g.items()):
    m=lambda n:np.array([r[n] for r in v],float)
    print(k,len(v),"main",m('main').mean(),"fix",m('fix').mean(),"one_main",m('one_main').mean(),"one",m('one').mean(),"T>0",m('T').mean(),"SE/SD main %.3f fix %.3f"%(m('se0').mean()/m('psi').std(ddof=1),m('se').mean()/m('psi').std(ddof=1)),"w med %.3f max %.2f w1 med %.3f"%(np.median(m('w')),m('w').max(),np.median(m('w1'))),"bias %.5f"%(m('psi')-m('t')).mean())
