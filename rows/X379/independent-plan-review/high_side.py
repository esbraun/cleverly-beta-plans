"""Own inputs with q near 1. Run beside own.py, with the repaired retry.py first on the path."""
from own import t,g,n,x,a,expit,np
print('--- high side')
for c in (4,9,13):
    t(f'centre {c} spread .1',expit(c+.1*x),a); t(f'centre {c} spread 1e-3',expit(c+1e-3*x),a)
    t(f'centre {c} constant+rounding',expit(c)+np.finfo(float).eps*g.integers(-3,4,n),a)
