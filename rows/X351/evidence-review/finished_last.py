"""Finding 6: the coding tests with a ranking that always takes the last iterate, and the independent minimum."""
import numpy as np,pytest,tests.unit.test_projection_basis as P
from cleverly.fluctuation import iterative
from tests.unit._source_mutation import mutate
def best(): return [P.SOLVERS["fixed"](P.law(k),c,iterate="best") for k in("binary","rare","lone") for c in(None,P.MIXED)]
f=best();print("winner",[x.best_iterate for x in f])
z=P.law("binary");n=[]
for k in range(1,12):
    s=P.raw_score(z,z.covariate(),P.SOLVERS["fixed"](z,max_iter=k).targeted.observed);n.append(float(np.sqrt(s@np.linalg.solve(P.information(z,z.covariate()),s))))
print("independent minimum at",int(np.argmin(n))+1)
with pytest.MonkeyPatch.context() as m:
    mutate(m,iterative,iterative,"_solve_fluctuation_bounded",[("iterate_norm(score) if state is None else state.norm,","-iterations,")])
    g=best();print("mutated",[x.best_iterate for x in g],"codings differ by",max(abs(a.targeted.observed-b.targeted.observed).max() for a,b in zip(g[::2],g[1::2])))
    P.test_a_solver_takes_the_same_walk_at_every_coding("binary","fixed");print("coding test still passes")
