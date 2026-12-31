from retry import *
from visible import CTMLE,ParametricOutcome,frame
from itertools import product
from time import process_time
from pathlib import Path
start=process_time()
def ep():
    exec(Path(__file__).with_name('n379b.py').read_text(),{})
ep()
install()
ep()
for c in [-4,-7,-9]:
    for cv in [False,True]:
        df=frame(c,.1,0)
        r=CTMLE(strategy='oat',q_bounds=(0.,1.),outcome_learner=ParametricOutcome(),
            treatment_learner=M(),cross_fit=cv,n_folds=5,simultaneous=False,
            estimands=('ey0','ey1','ate'),random_state=0).fit(df,outcome='Y',treatment='A').single()
        stack=st.fitted_stack(r)
        pr=stack.problem
        theta=stack.theta
        J=pr.blocks(theta).jacobian
        cols=[i for j in range(2) for i in range(*pr.slices[f'psi[{j}]'].indices(len(theta)))]
        analytic=st.corrected_curves(pr,theta).curves
        nretry=len(pr.maps)
        from copy import deepcopy
        pr=deepcopy(pr)
        theta=theta.copy()
        P=np.polynomial.Polynomial
        for j,k in product(range(2),range(pr.n_folds)):
            if (j,k) in pr.maps: continue
            sl=pr.slices[pr.gamma_name(j,k)]
            b=P(theta[sl])(P([c,.1])).coef
            pr.maps[j,k]=(c,.1,b)
            theta[sl]=b
        J=pr.blocks(theta).jacobian
        # Differentiate all equations in fitted coordinates.
        h=1e-6
        D=np.array([pr.mass@(pr.rows(theta+e)-pr.rows(theta-e))/(2*h) for e in h*np.eye(len(theta))]).T
        other=-np.linalg.solve(D,pr.rows(theta).T).T[:,cols]
        print(c,cv,nretry,'gap',stack.targeted_mismatch,'J',np.max(abs(D-J)),
              'curve',np.max(abs(analytic-other)),'size',np.max(abs(analytic)))
print('CPU',process_time()-start)

