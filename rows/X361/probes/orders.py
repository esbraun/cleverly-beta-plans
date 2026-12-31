"""python orders.py. Fixed splits, reversed guards and individual boundary checks."""
from attack import *
from tests.studies.canonical_drtmle import FixedFoldDRTMLE
from contextlib import redirect_stdout
from grid import Shares
install()
warnings.simplefilter('ignore')
f,_=M.draw('two','binary',1000,np.random.default_rng([50100,1000]))
def fit(g,b,o,kw):
    return FixedFoldDRTMLE(np.arange(len(f))%5,guard=g,n_folds=5,cross_fit=True,
          reduced_crossfit='foldwise',reduction=b,update_order=o,random_state=0,simultaneous=False,
          outcome_learner=LogisticRegression(C=np.inf,max_iter=2000),
          treatment_learner=LogisticRegression(C=np.inf,max_iter=2000),
          estimands=('ate','ey0','ey1'),**kw).fit(f,outcome='Y',treatment='A',
          covariates=['V','W'],treatment_probabilities={0:'p0',1:'p1'}).single()
with Path('orders.txt').open('w',newline='\n') as h, redirect_stdout(h):
    for b in ('univariate','bivariate'):
        for o in ('drtmle','benkeser'):
            a=fit((),b,o,reduced('tree'))
            r=fit(('g','Q'),b,o,reduced('tree'))
            compare(r,a)
            print(b,o,r.estimates['ate'].psi,r.extra['drtmle'].guard_in_force)
    for j,k in enumerate(reduced('cubic')):
        for count in (4,5):
            kw=reduced('cubic')|{k:(Shares if j==1 else Means)(count)}
            r=fit(('Q','g'),'univariate','drtmle',kw)
            print(k,count,r.estimates['ate'].psi,r.extra['drtmle'].guard_in_force)
            assert bool(r.solved_corrections)==(count==4)
            if count==5: compare(r,a)
