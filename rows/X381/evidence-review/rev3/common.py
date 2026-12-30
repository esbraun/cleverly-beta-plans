import sys, warnings
import numpy as np
from pathlib import Path
if 'today' not in sys.argv: sys.path.insert(0,str(Path('scratch/lib/src').resolve()))
sys.path.append(str(Path('plans/rows/X381/probes/fourth').resolve()))
from sweep import ec, frame, pattern, assess, BASE
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from collections import Counter
warnings.simplefilter('ignore')
assert BASE==('today' in sys.argv)
scales=['difference','log_ratio']
def setup(i,n=1200,right=True,folds=3,mode='',strong=False):
 d=frame(pattern(n,0.,1.),seed=i); w=d.W.to_numpy(); b=(abs(w)>.5)*1.; s=.15+.25*w
 rng=np.random.default_rng(700+i)
 if mode=='arms': d.A=rng.permutation(np.arange(n)%3)
 d.Y=rng.binomial(1,expit(-1+3*b*d.A if strong else -.4+.6*w+d.A*(.3+.8*b)))
 kw={}
 if mode in ['row','cluster','tiny']:
  kw['weights']='wt'
  if mode=='cluster': kw['cluster']='psu'; d.loc[d.psu==1,'wt']=10.
  if mode=='row': d.loc[0,'wt']=100.
  if mode=='tiny': d.loc[::3,'wt']=1e-14
 if mode=='arms':
  from tests.unit import test_score_silent_cells as helper
  from cleverly import ConditionalContrast
  helper.ConditionalContrast=lambda m: ConditionalContrast(m,treatment=1,reference=0)
 calls=[]; fn=ec.score_assessment
 ec.score_assessment=lambda *a,**k:calls.append((a,k))
 try: assess(d.assign(S=b),cross_fit=folds>1,n_folds=folds,outcome_learner=make_pipeline(PolynomialFeatures(2,include_bias=False),LogisticRegression(C=100)) if right else LogisticRegression(),**kw)
 finally: ec.score_assessment=fn
 (f,D,_),k=calls[0]
 def run(scale,s,z=None):
  return fn(f,D,dict(S=s) if z is None else dict(S=s,Z=z),**(k|dict(scale=scale)))
 return run,w,b,s
def last(a): return list(a.rows())[-1][-1]
def support(a): return a.status==a.compared.status=='supported'
if not BASE:
 orig=ec._pair_holds
 solve=ec._target_scores
 def spy(*a,**k):
  global target,data
  target=solve(*a,**k); data=a[1]
  return target
 ec._target_scores=spy
 def metrics(p,d,w,t,r):
  return ec._pair_outside(p,w,t,r),ec._numerator_score_ratio(p,t[:,None],r[:,None],d)
 def observe(*a):
  global met
  met=metrics(*a)
  return orig(*a)
 ec._pair_holds=observe
