from rates import run, settled, scores
from cleverly._support import longitudinal_score_reason,score_reason
from cleverly.estimators.tmle import _score_equations
from cleverly.validation.score import score_check

def reason(a):
    if hasattr(a,'converged'):
        return longitudinal_score_reason(a.diagnostics.score_equations())
    return score_reason(_score_equations(a,score_check(a)))

def report(x,c,w):
    e=next(iter(x.estimates.values()))
    print(e.psi,e.ci if e.supplies_inference else e.inference,e.support.label,
          settled(x),bool(reason(x)),e.support.reason[:120],
          [m.category.__name__ for m in w])
    print([(i,round(max(f.relative_score_norm for f in scores(a)),12),
            max(f.score_norm for f in scores(a)),bool(reason(a)))
           for i,a in enumerate(c) if not settled(a)])
if __name__=='__main__':
    for route in 'JRL':
        for opts in [{},dict(step_bound=.00001,max_iter=1),
                     dict(step_bound=.002 if route=='L' else .1,max_iter=1 if route=='L' else 5)]:
            print(route,opts)
            report(*run(route,J=10 if route=='J' else 16,**opts))
