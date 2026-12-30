"""D3. SE, spread and coverage of the in-sample ATE under the tmle3 pairing. JK1, 20 groups of 15.
Usage: sampling.py out first last"""
from screen import *
from scipy.integrate import quad
def truth():
    s=np.sqrt(1.16); den=lambda w:np.exp(-w*w/2/s/s)/s/np.sqrt(2*np.pi)
    return quad(lambda w:den(w)*(expit(.3+.5*w)-expit(-.2+.5*w)),-12,12)[0]
SET={'default':{},'sample_size':dict(step_bound=.05,max_iter=200,stopping='sample_size'),
     'scaled_var':dict(step_bound=.05,max_iter=200,stopping='scaled_var')}
if __name__=='__main__':
    T=truth()
    with open(sys.argv[1],'w') as f:
        for seed in range(int(sys.argv[2]),int(sys.argv[3])):
            d=point(seed,20,15,0); d['wt']=1.; design=jk(d,20); row=dict(seed=seed,truth=T)
            for k,o in SET.items():
                x=TMLE(outcome_learner=LR(),treatment_learner=LR(),cross_fit=False,random_state=0,simultaneous=False,estimands=('ate',),
                       replicate_variance='refit',**o).fit(CausalData.from_frame(d,outcome='Y',treatment='A',covariates=['W'],weights='wt',replicates=design))
                e=x.single()['ate']; i=e.supplies_inference
                row[k]=[e.psi,e.std_error if i else None,list(e.ci) if i else None,str(e.inference)]
            print(json.dumps(row),file=f,flush=True)
