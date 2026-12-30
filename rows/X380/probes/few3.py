"""Count committed few-cluster cells and compare actual public intervals on matched seeds."""
import csv,sys,time,warnings
from collections import Counter,defaultdict
from pathlib import Path
import guard as G
from cleverly.exceptions import CleverlyError
from oracle import S,M,law,D

point=sys.argv[1]=='point'
study=S if point else M
base=Path(study.__file__).parents[1]/'canonical'/study.__name__.split('.')[-1]
def selected(t):
    return not point or t.startswith(('msm_','projection_'))
def group(f,o):
    if point:return f.split('_known')[0].split('_estimated')[0]+' '+o
    return M.FITS[f][0]+' '+o.rsplit('_',1)[-1]
def rows(file):
    with (base/(file+'.csv')).open(encoding='utf8') as stream:
        yield from csv.DictReader(stream)
counts=Counter()
for r in rows('properties'):
    parts=r['cell'].split('-')
    if selected(parts[1]):
        counts[r['role']]+=1
        counts['rows']+=1
        if r['role']=='positive':
            counts['requests']+=int(float(r['requested_draws']))
print(counts,flush=True)
seconds=Counter()
for r in rows('property-timing'):
    if selected(r.get('option','')):
        seconds['committed h']+=float(r['cpu_seconds'])/3600
        seconds['keys']+=1
        seconds['reps']+=int(r['replicates'])
        seconds['largest key h']=max(seconds['largest key h'],float(r['cpu_seconds'])/3600)
print(seconds,flush=True)
def jobs():
    if point:
        for f,o,d,j in S.grid():
            if selected(o):
                yield f,o,d,j,range(2)
    else:
        for d,j in [('k3_l2_censored_survival',12),('k2_l3_none_survival',20),
                    ('k3_l3_censored_end',12),('k3_l2_none_competing',20)]:
            for f in M.FITS:
                yield f,'unequal40',d,j,range(8)
weights=[]
def monitor(pieces,jacobian,n,**kw):
    y=G.REAL(pieces,jacobian,n,**kw)
    x=G.L.first_order_curve(pieces,jacobian,n,kw.get('fixed'))
    weights.append(G.stats(y,x,kw)[3])
    return y
def sample(f,o,d,j,i,k):
    if point:
        frame=S.draw(d,j,o,S.draw_seed(d,o,j,i,'property'))
        fit=lambda:S.fit_result(f,o,d,frame,j)
    else:
        spec=law.DESIGNS_BY_NAME[d]
        frame=law.draw(spec,j,o,D.draw_seed(d,o,j,i,'property',M.SEED),latent='scaled')
        fit=lambda:M.fit_draw(f,spec,j,frame)
    weights.clear()
    G.install(monitor)
    k['attempts']+=1
    start=time.process_time()
    try:
        a=fit().estimates
    except (CleverlyError,ValueError,RuntimeError) as exc:
        k['refused']+=1
        return
    finally:
        k['seconds']+=time.process_time()-start
    k['reached']+=int(bool(weights))
    active=min(weights,default=1)<1
    k['acts']+=int(active)
    if active:
        G.install()
        b=fit().estimates
    else:b=a
    for col,v in a.items():
        w=b[col]
        s=v.supplies_inference
        t=w.supplies_inference
        k['label']+=int(v.support.label!=w.support.label)
        k['shown']+=int(s)
        k['lost']+=int(s and not t)
        k['new']+=int(t and not s)
        if s and t and v.plugin_std_error>0:
            r=w.plugin_std_error/v.plugin_std_error
            k['moved']+=int(abs(r-1)>1.e-9)
            k['>1%']+=int(abs(r-1)>.01)
            k['>10%']+=int(abs(r-1)>.1)
            if abs(r-1)>.5 and k['examples']<2:
                print('large',f,d,j,i,col,v.plugin_std_error,w.plugin_std_error,v.support.label,flush=True)
                k['examples']+=1

warnings.simplefilter('ignore')
tab=defaultdict(Counter)
for n,(f,o,d,j,reps) in enumerate(jobs()):
    for i in reps:sample(f,o,d,j,i,tab[group(f,o if point else d)])
    if n%100==0:print('through',n,flush=True)
for g,k in tab.items():print(g,k)
print('total',sum(tab.values(),Counter()))
