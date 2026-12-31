"""Route checks on complete cells. No patch on unsupported inputs."""
from cells import *
from cleverly.estimators.serialize import dumps, loads

def run(name,**kw):
    def change(f,r):
        data(60,8,8,100,.02,.98)(f,r)
        if name=='units': f['Y']*=100
        if name=='weight': f['WT']=np.where(f.index%3==0,2.,1.)
        if name=='zero':
            f['WT']=1.
            f.loc[560,['WT','Y']]=[0.,.88]
        if name=='one': f['Y']=.5
        if name in ['cluster','delete']: f['ID']=np.arange(len(f))%16
        if name=='shuffle': f.loc[:,:]=f.to_numpy()[r.permutation(len(f))]
    a=np.kron([1.,.074,.074,.074],[1.,0.])
    opts=dict(n=592,modify=change,q_bounds=(0,100 if name=='units' else 1))|kw
    for method in ([fit] if name=='one' else [fit,trial]):
        try:
            obj=method(349,**opts)
            if name=='saved': obj=loads(dumps(obj))
            e=read(obj,a)
            print(name,method.__name__,round(e.psi,8),e.inference,ci(e),e.support.label,flush=True)
        except Exception as err:
            print(name,method.__name__,type(err).__name__,str(err)[:155],flush=True)
if __name__=='__main__':
    warnings.simplefilter('ignore')
    for name in ['shuffle','saved','weight','zero','cluster','units','one']: run(name)
    run('fold',n_folds=2)
    run('repeat',n_folds=2,repeats=2)
    run('delete',cluster_variance='jackknife')
