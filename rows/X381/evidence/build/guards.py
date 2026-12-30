"""Check first fits, re-evaluation from saved inputs, and round trips of the reported rows."""
import pickle,sys,runpy,warnings
from pathlib import Path
import numpy as np
from cleverly.exceptions import CapabilityError,DataError
from cleverly import effect_curves as ec,CausalStudy,ConditionalContrast,PointTreatment
from cleverly.bases import Modifiers
from tests.unit.test_score_silent_cells import frame,pattern,assess,LogisticRegression
warnings.simplefilter('ignore')
probes=Path(__file__).resolve().parents[2]/'probes'
exec((probes/'third/routes3.py').read_text().split('for name, (data, kw)')[0])
def snap(result):
 return (result.span,[(c,k,e.psi,e.plugin_std_error,e.support.label,e.inference,e.score_offset,e.influence_curve.tobytes(),[(x.coefficients.tobytes(),x.row_count) for x in e.deciding]) for c,k,e in result.rows()])
CASES['weighted clusters']=(w.assign(wt=np.where(w.psu==0,0.,w.wt*(1+w.psu%5))),dict(weights='wt',cluster='psu'))
for name in ['weighted clusters','iid','pair','weights','cluster','jackknife','missing']:
 data,kw=CASES[name]
 for scale in ['difference','log_ratio']:
  args,k=capture(data,scale,**kw)
  f,D,scores=args
  s=.15+.25*data.W.to_numpy()
  w=np.asarray(D.weights)
  for saved in [False,True]:
   fit,rows=pickle.loads(pickle.dumps((f,D))) if saved else (f,D)
   def call(a,b):
    return shipped(fit,rows,{'S':a,'Z':b},**k)
   a=call(s,s+.1)
   assert snap(a)==snap(pickle.loads(pickle.dumps(a)))
   if not saved: original=snap(a)
   else: assert snap(a)==original
   for bad in (np.ones_like(s),1e31*s,1e-32*s,s,np.where(np.arange(len(s))==0,np.inf,s),s+1e-11*np.sign(s)):
    for reverse in [False,True]:
     try:call(*((bad,s) if reverse else (s,bad)))
     except DataError as ex:
      assert any(x in str(ex) for x in ('constant up to rounding','other units','same value','finite','too close')),ex
     else:raise AssertionError((name,scale,reverse,bad[:3]))
   if name=='weights':
    assert snap(call(np.where(w==0,1e200,s),s+.1))==original
   # Force a pooled fit with equal arm predictions and zero residuals. Opposite
   # binary scores then have equal losses, on both scales.
   from dataclasses import replace
   target=ec._target_scores
   def identical(*args,**kw):
    fit=target(*args,**kw)
    half=np.full(len(s),.5)
    return replace(fit,pooled=replace(fit.pooled,q_t=half,q_r=half,y=half))
   ec._target_scores=identical
   try:
    b=(s>.15).astype(float)
    try:call(b,-b)
    except DataError as ex:assert "differ by the same amount" in str(ex),ex
    else:raise AssertionError("constant loss")
   finally:ec._target_scores=target
  declared={key:kw[key] for key in ('weights','cluster','missingness','replicates') if key in kw}
  study=CausalStudy(data.assign(X=np.where(w==0,9.,2*s)),design=PointTreatment(outcome='Y',treatment='A',adjustment=('W','S'),**declared))
  effect=study.identify(ConditionalContrast(Modifiers(['S'])))
  effect._register_curve(2*s)
  for ef in (effect,pickle.loads(pickle.dumps(effect))):
   try:ef.assess_score('X',score_kind='external',computed_from=['W'],scale=scale)
   except CapabilityError as ex:assert "fitted on the rows" in str(ex)
   else:raise AssertionError("fitted copy")
  print(name,scale,'ok')
for opt in ['strata','n_bootstrap']:
 design=PointTreatment(outcome='Y',treatment='A',adjustment=('W','S'),**({'strata':('S',)} if opt=='strata' else {}))
 ef=CausalStudy(d,design=design).identify(ConditionalContrast(Modifiers(['S'])))
 try:ef.assess_score('S',computed_from=['S'],score_kind='external',**({'n_bootstrap':20} if opt=='n_bootstrap' else {}))
 except CapabilityError as e: print(opt,'unsupported',str(e)[:110])
 else:raise AssertionError(opt)
