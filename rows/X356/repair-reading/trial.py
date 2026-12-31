# Reuse only the fit constructors from probe.py.
exec((here/'probe.py').read_text().split('f=sample(71)')[0])
import cleverly.estimators.reduced as red
pool=red._pooled_column
def trial(*args,**kw):
    if kw['nuisance'].folds.is_single and kw.get('fit_design') is not None:
        mask=kw['fit_mask']
        diff=mask & (kw['fit_design']!=kw['design'])
        print('changed training rows',diff.sum(),'positive',sum(diff & (kw['data'].weights>0)))
        kw['fit_design']=None
    return pool(*args,**kw)
red._pooled_column=trial
f=sample(71)
for kind in ('hist','ridge','line','cart'):
    key='zero'+kind
    fit(f,key,'in',2,kind)
for kind in ('line','cart'):
    fit(f,'checkFalse5'+kind,'pooled',5,kind)
for version in ('base','tmle'):
    d=np.load(here/(version+'.npz'))
    print('differs from',version,[k for k in out if out[k].tobytes()!=d[k].tobytes()])
