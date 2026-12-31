import sys,os,warnings; warnings.simplefilter('ignore')
on=sys.argv[1]=='on'
sys.path[:0]=[os.environ['X385_REPLAY']]
import inject
if on: inject.install()
import streams
inject.observe(on)
import cleverly.estimators.tmle as t
from tests.studies import _learned_rule_contrast_comparators_law as L
for i,primary,key,seed,loop,rows in streams.binding('learned-rule-fold-covariance',0,24):
    if i!=23 or not primary: continue
    inject.flags.clear(); x=loop['draw'](key) if loop['draw'] else None
    try: r=loop['fit_one'](key,x); print(rows[0]['cell'],'rows',str(r)[:300])
    except Exception as e:
        import withheld; print('classified',withheld.refused(e)); tb=e.__traceback__
        while tb.tb_next: tb=tb.tb_next
        print(rows[0]['cell'],type(e).__name__,str(e)[:300]); f=tb.tb_frame
        print(f.f_code.co_filename,tb.tb_lineno); est=f.f_locals.get('estimate')
        if est is not None: print(est.inference, est.psi, getattr(est,'plugin_std_error',None), est.supplies_inference)
    print('flags',sorted(set(inject.flags)))
