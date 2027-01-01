from check import run,cell,DecisionTreeClassifier
for shift in (1,0):
    _,e,f,w=run(cell(),shift,step_size=.02,alpha=.9999995,outcome_learner=DecisionTreeClassifier(random_state=0))
    print(shift,round(e.psi,6),f.n_iter,f.converged,e.inference,e.support.label,w,flush=True)
    assert not f.converged and "ConvergenceWarning" in w
