"""The 11 refusals: what was lost, and whether the true count (cells + 3 - linear in place of 2*cells) keeps them."""
from lib import *
import inspect,re
exec(open('/tmp/x/redundant.py').read().split("if part=='k'")[0].replace('part=sys.argv[1]','part=""'))
raw=ec._pair_lost; sd=ec._score_directions; seen=[]
ns=vars(ec).copy(); exec(inspect.getsource(raw).replace('if own <= _PAIR_ROUNDING:','global OWN; OWN=own\n    if own==0:'),ns)
def spy(*x):
    r=raw(*x); u=ns['_pair_lost'](*x); seen.append((x[-1],ns['OWN']/2.2e-16,r[0],u[1])); return r
ec._pair_lost=spy
src=inspect.getsource(sd); assert 'min(2 * cells, 2' in src
n2=vars(ec).copy(); exec(src.replace('min(2 * cells, 2','min(cells + 3 - linear, 2'),n2)
def show(tag,d,scale):
    for name,f in (('shipped',sd),('true count',n2['_score_directions'])):
        ec._score_directions=f; seen.clear(); o=read(d,scale,cluster='psu')
        ax=[ec._axis('x',d[c].to_numpy(float),np.ones(len(d))) for c in 'SZ']
        print(tag,name,'count',f(ax,scale,np.ones(len(d),bool)),o[0],o[1],o[3],['held %s own %.3g eps share %.2g ratio %.2g'%s for s in seen])
for k,seed in ((3,4),(3,5),(5,5)):
    for name,f in PAIRS.items():
        d=stack(one_of(k,seed),40); show((k,seed,name),d.assign(Z=f(d.S)),'log_ratio')
for seed in (4,5):
    d=stack(one_of(4,seed),40); r=d.S.rank(method='dense').to_numpy(); show(('4cells',seed),d.assign(Z=[{1:.5,2:-.25,3:.75,4:0.}[int(x)] for x in r]),'log_ratio')
for seed in (4,5):
    d=stack(one_of(4,seed),40); r=d.S.rank(method='dense').to_numpy(); show(('4cells square',seed),d.assign(Z=[{1:.25,2:.0,3:.0,4:1.}[int(x)] for x in r]),'log_ratio')
