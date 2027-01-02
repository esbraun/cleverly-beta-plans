"""Run on either checkout. Old code sees excluded rows, so the tuple check runs."""
import timeit
import numpy as np
from cleverly.interventions import policy as p
n=200_000
x=np.arange(n)
natural=np.column_stack((x%2,(x//2)%2,x/n)).astype(float)
weights=np.ones(n)
weights[::31]=0
rows=np.ones(n,bool)
components=(p.JointComponent('A',(0,1)),p.JointComponent('B',(0,1)),p.JointComponent('D'))
branches=[(.5,natural),(.5,natural[::-1])]
check=p.check_required_cells if hasattr(p,'check_required_cells') else p.check_excluded_cells
times=timeit.repeat(lambda:check(components,natural,branches,rows,weights,'mixed'),number=1,repeat=5)
print(check.__name__,n,"rows, two branches, seconds",times,"median",np.median(times))
