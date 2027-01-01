from fit import fit, design, MSM, np
from sklearn.tree import DecisionTreeClassifier
from time import process_time

def full(a,w):
    return np.column_stack([design(1-a,w),design(a,w)])

def ordinary(i):
    seed=837409100+i
    v=np.random.default_rng(seed).integers(0,3,400)
    return dict(msm=MSM(design=full,terms=tuple("abcdef"),design_kind="known"),
                risk=np.choose(v,[.08,.3,.5]),
                outcome_learner=DecisionTreeClassifier(max_depth=5,min_samples_leaf=5,random_state=17),
                max_iter=20)

from fit import Pilot
class External(Pilot):
    def predict_proba(self,X):
        p=np.where(np.asarray(X)[:,1]==2,.015,.25)
        return np.column_stack([1-p,p])

def settings(i,kind):
    args=ordinary(i)
    if kind=='fixed':
        args.update(step_search=False)
    if kind=='external':
        v=np.random.default_rng(837409100+i).integers(0,3,400)
        args.update(risk=np.choose(v,[.25,.35,.15]),outcome_learner=External())
    return args

if __name__=='__main__':
    for kind,rule,b in [('tree','scaled_var',.5),('tree','sample_size',.5),
                        ('tree','relative',.5),('tree','scaled_var',None),
                        ('fixed','scaled_var',.02),('fixed','sample_size',.01),
                        ('external','scaled_var',.5),('external','relative',.5)]:
        t=process_time()
        changed=solved=0
        for i in range(100):
            args=settings(i,kind)
            f,r,w=fit(837409100+i,rule,bound=b,**args)
            solved+=int(f.converged)
            if f.best_iterate!=f.n_iter:
                g,s,z=fit(837409100+i,rule,'last',b,**args)
                if g.converged and not f.converged:
                    changed+=1
                    print(rule,b,i,f.best_iterate,f.n_iter,f.rule_ratio,g.rule_ratio)
        print(kind,rule,b,changed,solved,process_time()-t)
