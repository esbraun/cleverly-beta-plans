"""After D1: working models over regimens, every number, for a comparison of two trees. Usage: msm_screen.py out first last"""
from screen import *
from cleverly.msm import MSM
def fitm(seed,rare,route,surv='iterated_mean',**o):
    d=panel(seed,40,8,rare); J=40
    kw=dict(random_state=0,simultaneous=False,outcome_learner=LR(),treatment_learner=LR(),n_folds=2 if route=='J' else 1,**o)
    kw|=dict(cluster_variance='jackknife') if route=='J' else dict(replicate_variance='refit')
    des=lambda lab,h,b:np.column_stack([np.ones(len(b)),np.full(len(b),{'one':2.,'mid':1.,'zero':0.}[lab])])
    kw['msm']=MSM(design=des,terms=('one','dose'),design_kind='known')
    args=dict(treatment=['a1','a2'],baseline=['w'],weights='wt',outcome='y2',time_varying=[[],['l1']])
    args|=dict(id='g') if route=='J' else dict(replicates=jk(d,J))
    if surv=='iterated_mean': kw['pseudo_learner']=LinearRegression()
    return LTMLE({'one':[1,1],'mid':[0,1],'zero':[0,0]},**kw).fit(LongitudinalData.from_frame(d,**args))
if __name__=='__main__':
    with open(sys.argv[1],'w') as f:
        for seed in range(int(sys.argv[2]),int(sys.argv[3])):
            for route in 'JR':
                for rare in (0,1):
                    for o in ({},dict(step_bound=.05,max_iter=100,stopping='scaled_var')):
                        try: x=fitm(seed,rare,route,**o); out={k:[e.psi,str(e.inference),e.variance] for k,e in x.estimates.items()}
                        except Exception as err: out=type(err).__name__
                        print(json.dumps([route,rare,seed,len(o),out]),file=f,flush=True)
