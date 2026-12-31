import sys,inspect,warnings,traceback
from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve()==Path(sys.argv[1],'src/cleverly/__init__.py').resolve()
print(sys.argv[1],'import verified')
warnings.simplefilter('ignore')
from tests.unit import test_deep_ltmle_stack_screen as t
from cleverly.longitudinal import sequential as s
from tests.unit.test_positive_weight_nodes import _est,_sample,PANEL,LTMLE
def change(mod,fn,a,b):
    source=inspect.getsource(fn)
    assert source.count(a)==1
    exec(compile(source.replace(a,b),inspect.getfile(fn),'exec',__future__.annotations.compiler_flag),vars(mod))
import __future__
prior={}
exec('def test_one_bin_is_the_shipped_fluctuation'+Path('scratch/old.txt').read_text().split('def test_one_bin_is_the_shipped_fluctuation')[1],vars(t),prior)
original=t.screen.strata_fluctuation
def trial(name):
    try: t.test_one_bin_is_the_shipped_fluctuation()
    except AssertionError as e:
        print(name,'FAIL',traceback.extract_tb(e.__traceback__)[-1].lineno)
    else: print(name,'PASS')
    try: prior['test_one_bin_is_the_shipped_fluctuation']()
    except AssertionError: print('prior FAIL')
    else: print('prior PASS')
    def stats():
        r=_est(LTMLE).fit(_sample(),**PANEL)
        f=r.fits['a @ t=2']
        step=next(v for v in f.steps if v.time==2)
        live=step.trained_on & (f.obs_weights>0)
        return [v.fluctuation.n_iter for v in f.steps], 'max initial/targeted', float(max(abs(step.initial[live]))),float(max(abs(step.targeted[live])))
    print('shipped',stats())
    with t.screen.strata_fluctuation(1): print('patched',stats())
trial('baseline')
change(t.screen,original,'obs_weights=obs_weights,','obs_weights=np.ones_like(obs_weights),')
trial('forward ones')
t.screen.strata_fluctuation=original
change(s,s._fluctuate_node,'rows = fitted_on & (obs_weights > 0.0)','rows = fitted_on')
trial('shared ignore')


