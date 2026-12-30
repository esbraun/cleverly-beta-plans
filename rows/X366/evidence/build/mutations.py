"""Call each test on a transient function replacement, restoring it even on failure."""
import inspect, textwrap, warnings, importlib
from pathlib import Path
from unittest.mock import patch
import cleverly
from cleverly.estimators import TMLE as T,CTMLE as C
import tests.unit.test_weightless_fold as u
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
B=importlib.import_module('cleverly.inference.bootstrap')
R=importlib.import_module('cleverly.inference.results')
I=importlib.import_module('cleverly.inference.influence')
warnings.simplefilter('ignore')
def edit(obj,name,old,new):
    fn=getattr(obj,name)
    source=textwrap.dedent(inspect.getsource(fn))
    assert source.count(old)==1,(name,old)
    scope=fn.__globals__.copy()
    if obj is C:
        source=source.replace('super()', 'super(CTMLE, self)')
    exec('from __future__ import annotations\n'+source.replace(old,new),scope)
    return patch.object(obj,name,scope[name])
def check(label,mutation,test,*args):
    with mutation:
        try: test(*args)
        except BaseException as ex:
            print(label,test.__name__,type(ex).__name__,str(ex).strip().split('\n')[0][:125])
        else: raise AssertionError(label+' SURVIVED')
guard='_refuse_folds_without_a_value'
replay='_retarget_detailed'
first=u.test_required_fold_before_learning
check('T1 late',edit(T,'_repeat_draws','self._refuse_folds_without_a_value(', 'False and self._refuse_folds_without_a_value('),first,'fold',False)
check('T1 first only',edit(T,guard,'enumerate(folds)','enumerate(folds[:1])'),first,'fold',False)
check('T1 learned omitted',edit(T,'_repeat_draws','learned=self.learned_rule is not None','learned=False'),first,'pooled',True)
for case,call in [('cluster','self._preflight_cluster_validation_folds'),('cell','refuse_empty_stratum_folds')]:
    check('T2 '+case,edit(T,replay,call+'(data, (nuisance.folds,))','pass'),u.test_retarget_design,case)
call='self._refuse_folds_without_a_value(data, requested, (nuisance.folds,))'
check('T2 omit',edit(T,replay,call,'pass'),u.test_retarget,'pooled')
check('T2 learned',edit(T,replay,call,call[:-1]+', learned=self.learned_rule is not None)'),u.test_retarget,'pooled')
check('T3 unguarded refits',edit(B,'_run_draws','return call(draw)','with __import__("unittest.mock").mock.patch.object(__import__("cleverly.estimators",fromlist=["TMLE"]).TMLE,"_refuse_folds_without_a_value",lambda *a,**k: None): return call(draw)'),u.test_partial_loss)
path=Path('../tmp')
for label,predicate in [('all raise','True'),('hide other','False'),('only one cause','n_weightless != n_failed')]:
    check('T3 '+label,edit(B,'_run_draws','not successes and not n_weightless','not successes and '+predicate),u.test_mixed_failures if label=='only one cause' else u.test_total_loss,*(() if label=='only one cause' else (path,'fold')))
check('T3 no count',edit(R,'derived_bootstrap','n_weightless=bootstrap.n_weightless','n_weightless=0'),u.test_total_loss,path,'fold')
skip='if not np.any(data.weights[test] > 0.0):'
check('T3 no rescue',edit(T,'_submodel',skip,'if False:'),u.test_rescued_refit)
for target in ('att','atc'):
    check('T4 only conditioning '+target,edit(T,guard,'for share in shares','for share in (shares[1:] if "att" in targets else shares[:1])'),u.test_arm_shares,3,True,target)
check('T4 two arms',edit(T,guard,'for share in shares','for share in shares[:2]'),u.test_arm_shares,3,True,'att')
check('T4 positive only',edit(T,guard,'0.0 < share < 1.0','0.0 < share'),u.test_rounded_share)
check('T5 covariate',edit(T,'_submodel',skip,'if False:'),u.test_stacked_oracle,'att')
check('T5 solve',edit(T,'_solve_by_fold','if np.any(data.weights[test] > 0.0):','if True:'),u.test_stacked_oracle,'ate')
# Give the rows of the weightless fold a nonzero contribution to variance.
def wrong_variance(influence_curve,cluster=None,centring=None):
    from tests.unit.test_weightless_fold import LABELS
    ic=np.asarray(influence_curve)
    if len(ic)==len(LABELS):
        ic=ic+(LABELS==1)
    return float(np.var(ic,ddof=1)/len(ic))
from contextlib import contextmanager
@contextmanager
def variance_mutation():
    original=I.influence_variance.__code__
    try:
        I.influence_variance.__code__=wrong_variance.__code__
        yield
    finally:
        I.influence_variance.__code__=original
check('T5 variance',variance_mutation(),u.test_stacked_oracle,'ate')
@contextmanager
def per_draw():
    from cleverly.estimators.tmle import weightless_folds
    from cleverly.exceptions import DataError
    original=C._preflight_selection_folds
    def too_late(self,data,seed):
        selection=self._selection_partition(data,seed)
        empty=weightless_folds(data.weights,[ix for _,ix in selection],kind="selection fold")
        if empty:raise DataError("; ".join(empty.values()))
        original(self,data,seed)
    with patch.object(C,'_repeat_draws',T._repeat_draws),patch.object(C,'_preflight_selection_folds',too_late):
        yield
check('T6 inside draw',per_draw(),u.test_selection_support)
check('T6 outer',edit(C,'_repeat_draws','selection = self._selection_partition(data, seed)','selection = splits[repeat][0]'),u.test_selection_support)
check('T7 too little',patch.object(T,guard,lambda *a,**k:None),u.test_random_support)
check('T7 too much',edit(T,guard,'if empty and (self.cv_evaluation or learned):','if empty:'),u.test_random_support)
print('restored')
