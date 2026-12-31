import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'probes'))
import numpy as np, warnings
from scipy.special import expit
import retry
from cleverly.learners.parametric import ParametricMechanism as M
raw=retry.base
def t(name,q,a,w=None,d=3):
    out=[]
    for f in (raw,retry.fit):
        m=M(degree=d); retry.rescues.clear()
        with warnings.catch_warnings(record=True) as W:
            warnings.simplefilter('always')
            try: f(m,q,a,w); p=retry.pred(m,q); out.append('ok p[%.4f,%.4f] it%d%s'%(p.min(),p.max(),m.diagnostics_.iterations,' RESCUED' if retry.rescues else ''))
            except Exception as e: out.append(type(e).__name__+':'+str(e)[:60])
        if W: out[-1]+=' W:'+str(W[0].message)[:40]
    print(name,'|',out[0],'|',out[1])
g=np.random.default_rng(1); n=400; x=g.normal(size=n); a=g.binomial(1,expit(x)).astype(float)
t('constant q',np.full(n,.3),a)
t('constant q + rounding',.3+1e-16*g.integers(-3,4,n),a); t('same d1',.3+1e-16*g.integers(-3,4,n),a,d=1)
for s in (1e-9,1e-7,1e-5,1e-3): t(f'spread {s} d1',expit(-1+s*x),a,d=1); t(f'spread {s} d3',expit(-1+s*x),a)
t('two-valued q',np.where(x>0,.2,.4),a); t('two-valued d1',np.where(x>0,.2,.4),a,d=1)
t('lognormal logit',expit(-4+.1*np.exp(1.5*x)),a)
t('t2 logit',expit(-7+.1*g.standard_t(2,n)),a)
t('one far row',expit(np.r_[-7+.1*x[:-1],3.]),a)
t('90% clipped',np.where(np.arange(n)<360,0,expit(-9+.3*x)),a)
w=g.exponential(size=n); w[:200]=0
t('half zero weights',expit(-7+.1*x),a,w); t('unit weights x1e12',expit(-7+.1*x),a,w*1e12)
t('weights 1e-300',expit(-7+.1*x),a,np.full(n,1e-300)); w2=np.ones(n);w2[0]=1e-320;t('one denormal weight',expit(-7+.1*x),a,w2); t('.. same, centre 0',expit(x),a,w2)
t('huge weights overflow',expit(-7+.1*x),a,np.full(n,1e307))
t('one treated',expit(-7+.1*x),np.eye(n)[0]); t('five treated',expit(-7+.1*x),(np.arange(n)<5)*1.); t('separated tail',expit(-7+.1*x),(x>0)*1.)
t('separated but 1',expit(-7+.1*x),np.where(np.arange(n)==3,1-(x>0),x>0)*1.)
t('all same',expit(-7+.1*x),np.ones(n)); t('degree 6',expit(-4+.3*x),a,d=6)
