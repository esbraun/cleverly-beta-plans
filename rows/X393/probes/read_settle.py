"""Read the declared draws of declared-settle.md. Usage: read_settle.py <dir of outputs>"""
import sys,json,glob
import numpy as np
D=sys.argv[1]
def load(tag,name):
    return [json.loads(l) for f in sorted(glob.glob(f'{D}/{tag}-{name}-*')) if not f.endswith('.err') for l in open(f)]
key=lambda r:(r['cell'],r['seed'],r['rare'],json.dumps(r['opts']))
def pair(name):
    a,b=({key(r):r for r in load(t,name)} for t in('main','rule'))
    assert a.keys()==b.keys(),(len(a),len(b)); return [(k,a[k],b[k]) for k in a]
# D1
P=pair('screen'); fits=[p for p in P if 'error' not in p[1]['out']]
print('D1 fits',len(P),'returned',len(fits),'full fits short',sum(not p[1]['full'] for p in fits),
      'estimates',sum(len(p[1]['out']) for p in fits),'intervals main',sum(v[3] is not None for p in fits for v in p[1]['out'].values()),
      'intervals rule',sum(v[3] is not None for p in fits for v in p[2]['out'].values()),'fits that differ in any bit',sum(p[1]['out']!=p[2]['out'] for p in P))
for p in P:
    if p[1]['out']!=p[2]['out']: print('  differs',p[0],[(k,v,p[2]['out'].get(k)) for k,v in p[1]['out'].items() if v!=p[2]['out'].get(k)][:2])
print('  errors',{str(p[1]['out']['error'])[:60] for p in P if 'error' in p[1]['out']})
# D2
for t in('main','rule'):
    R=load(t,'controls'); base={(r['cell'],r['seed']):r['out'] for r in R if not r['opts']}; g={}
    for r in R:
        if not r['opts']: continue
        for k,v in r['out'].items():
            b=base[r['cell'],r['seed']][k]; q=g.setdefault((r['cell'],str(r['opts'])),[[],0,0])
            if b[3] is None: continue
            if v[3] is None: q[1]+=1
            else: q[0].append(np.sqrt(v[2]/b[2])-1)
    print('D2',t)
    for k,(e,lost,_) in g.items(): print('  ',*k,'n',len(e),'lost',lost,'SE error min %.4g max %.4g'%(min(e),max(e)) if e else '')
# D3
for t in('main','rule'):
    R=load(t,'sampling'); T=R[0]['truth']; print('D3',t,len(R),'truth',round(T,5))
    for k in('default','sample_size','scaled_var'):
        X=[r[k] for r in R]; s=[x for x in X if x[2]]
        sd=np.std([x[0] for x in s],ddof=1); se=np.array([x[1] for x in s])
        print('  ',k,'shown',len(s),'bias %.4f'%(np.mean([x[0] for x in s])-T),'SE/spread %.3f'%(se.mean()/sd),'cover %.3f'%np.mean([x[2][0]<=T<=x[2][1] for x in s]),
              'width %.4f'%np.mean([x[2][1]-x[2][0] for x in s]),'SE over default: median %.3f, 5%% %.3f, 95%% %.3f'%tuple(np.quantile([x[k][1]/x['default'][1] for x in R if x[k][2] and x['default'][2]],[.5,.05,.95])))
# D4
M,U=({r[0]:r[1:] for r in load(t,'mixed369')} for t in('main','rule'))
ok=[s for s in M if len(M[s])==2]
sh=[s for s in ok if M[s][0][1] is not None and M[s][1][1] is not None and abs(M[s][0][1]/M[s][1][1]-1)<1e-9]
print('D4 fits',len(ok),'shown on main',sum(M[s][0][1] is not None for s in ok),'and equal to the fit alone',len(sh),'of these shown with the rule',sum(U[s][0][1]==M[s][0][1] for s in sh),'any difference',sum(M[s]!=U[s] for s in M))
# D5
P=pair('pinned'); g={}
for k,a,b in P:
    if 'error' in a['out']: continue
    q=g.setdefault((k[0],k[2],a['full']),[0,0,0]); q[0]+=1
    q[1]+=sum(v[3] is not None for v in a['out'].values()); q[2]+=sum(v[3] is not None for v in b['out'].values())
print('D5 cell, rare, full converged: fits, intervals main, intervals rule'); [print('  ',k,v) for k,v in sorted(g.items())]
print('CPU s',sum(r.get('cpu',0) for t in('main','rule') for n in('screen','controls','pinned') for r in load(t,n)))
