"""Run from tmle with run.ps1. Replace only the specified definition, then restore it."""
import contextlib, io, inspect, os, pathlib, sys, textwrap, uuid
import pytest
from cleverly import effect_curves as ec
from cleverly.study import IdentifiedEffect
from cleverly.inference._projection_leverage import Corrected
A='tests/unit/test_score_assessment_tmle.py'
S='tests/unit/test_score_silent_cells.py'
def run(name, test, owner, attr, *edits):
 if len(sys.argv)>1 and name not in sys.argv[1:]:return
 before=getattr(owner,attr)
 if callable(before):
  code=textwrap.dedent(inspect.getsource(before))
  for old,new in zip(edits[::2],edits[1::2],strict=True):
   assert code.count(old)==1,(name,old)
   code=code.replace(old,new)
  ns={}
  exec('from __future__ import annotations\n'+code,before.__globals__,ns)
  after=ns[attr]
 else: after=edits[0]
 with pytest.MonkeyPatch.context() as m:
  m.setattr(owner,attr,after)
  if name=='nomask':
   f=ec._alternate_log_ratio
   src=inspect.getsource(f).replace('at_t[w == 0] = at_r[w == 0] = 0.0','pass')
   assert src!=inspect.getsource(f)
   ns={};exec('from __future__ import annotations\n'+src,vars(ec),ns)
   m.setattr(ec,f.__name__,ns[f.__name__])
  out=io.StringIO()
  os.environ['PYTEST_ADDOPTS']=f'-p no:cacheprovider --basetemp=../tmp/{uuid.uuid4()}'
  with contextlib.redirect_stdout(out),contextlib.redirect_stderr(out):
   status=pytest.main(['-q','-x','--tb=short','--disable-warnings',A,S,'-k',test])
 assert getattr(owner,attr) is before
 lines=out.getvalue().splitlines()
 print(name,status.name,next((l for l in lines if l.startswith('FAILED')),lines[-1]),next((l[:120] for l in lines if l.startswith('E ')),''),flush=True)
 if status!=1:print('\n'.join(lines[-5:]))
def e(name,test,attr,*edits):run(name,test,ec,attr,*edits)
e('nocentre','test_t2_a_change','_axis','deviation = values - centre','deviation = values','(raw - centre)','raw','-centre / spread','0.')
e('noscale','test_t1_the_exact_law','_axis','peak * math.sqrt(float(mass @ (deviation / peak) ** 2))','1.')
e('intercept','test_t1_the_exact_law','_axis','-centre / spread','0.')
run('curveback','test_t2_a_change',Corrected,'mapped','self.curve @ rows.T','self.curve')
run('deciding','test_t2_a_change',Corrected,'mapped','rows=rows if','rows=None if')
e('swapped','test_t6_two_scores','score_assessment','rows[own, own] = axis.back','rows[own, own] = axes[-1-index].back')
e('nomask','test_t4_the_order or test_t4_rows','_target_scores','columns[np.asarray(data.weights) == 0] = 0.0','pass')
e('nofill','test_t4_rows','_axis','np.where(on, score, values[0])','score')
e('riskraw','test_t3_the_log_ratio','_log_ratio_numerators','_softplus_change(-axis.centre, -step) / axis.spread','np.logaddexp(0., -axis.raw)/max(1.,np.max(abs(axis.raw)))','_softplus_change(axis.centre, step) / axis.spread','np.logaddexp(0.,axis.raw)/max(1.,np.max(abs(axis.raw)))')
e('softplus','test_t3_the_log_ratio','_softplus_change','< 1.0','< 0.0')
e('lastrank','test_t11_a_rank','_alternate_log_ratio','full = widest','full = int(span["rank"])')
e('label','test_t11_a_rank','score_assessment','targeted.span["out_of_span"] > _SPAN_NEGLIGIBLE','targeted.span["reduced"] > 0')
e('zero_limit','test_t11_a_rank','_SPAN_NEGLIGIBLE',0.)
e('pairloss','test_t10_the_paired_row','score_assessment','gap = s - z','gap = (s+1.)-(z+1.)')
e('pairsize','test_t10_the_paired_row','score_assessment','[-1] * pair_loading.size','[-1]')
e('paircurve','test_t10_the_paired_row','score_assessment','record.curve[:, -1] * pair_loading.size','record.curve[:, 0]-record.curve[:, 3]')
e('eight','test_t5_refusals','_ROUNDINGS',8.)
e('bound','test_t5_refusals','_LARGEST_SCORE',1e31)
e('twocolumns','test_t13_a_score','_corrected_scores','terms = plug_in.shape[1]','if pair is not None:\n        reads[3]=0.; reads[3,0]=peaks[0]; reads[3,2]=-pair.size*peaks[2]\n    terms = plug_in.shape[1]')
e('nopeaks','test_t13_an_interval','_corrected_scores','np.where(peaks > 0.0, peaks, 1.0)','np.ones_like(peaks)')
e('oldbound','test_t14_a_registered','_REDUCED_SPAN_BOUND',1e-3)
e('onestepraw','test_t8_the_substitution_equals_the_one_step','_one_step_estimates','axis.z','axis.raw','beta = axis.back @ beta','pass')
for key,attr in [('pairline','_PAIR_OUTSIDE_BOUND'),('lostline','_PAIR_ERROR_BOUND')]:
 e(key,'test_t15_a_lost_part_without' if key=='pairline' else 'test_t15_a_small_lost',attr,float('inf'))
for key,term in [('lostmean','2.0 * error(centred)'),('lostnoise','abs(mean)')]:
 e(key,'test_t15_a_small_lost','_pair_lost','(abs(mean) + 2.0 * error(centred))',term)
e('lostrows','test_t15_a_small_lost and cluster','_pair_lost','cluster=data.cluster','cluster=None')
e('lostdesign','test_t15_a_small_lost and replicates','_pair_lost','if data.replicates is None:','if True:')
run('curveallrows','test_t16_a_fitted',IdentifiedEffect,'_external_score_on','np.allclose(score[on], curve[on])','np.allclose(score, curve)')
run('silent','test_a_constant_cell_of_a_binary_score and not stops',ec._SilentScores,'calibration','np.column_stack([np.ones(self.weights.size), self.scores[index]])','self.loadings[index].phi')
e('ordinary','test_first_draw_of_each','_axis','-centre / spread','0.')

e('separate','test_t10_the_paired_row and log_ratio','score_assessment','lost, augmented = q_t * at_1 + q_r * at_0, d_t * at_1 + d_r * at_0','lost, augmented = plug_in(s)-plug_in(z), augmented_loss(s)-augmented_loss(z)')
