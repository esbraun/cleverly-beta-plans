from common import *
import inspect,textwrap
orig=TMLE._projection_leverage
src=textwrap.dedent(inspect.getsource(orig))
src=src.replace('for code, rows in enumerate(weighted):','''active=list(weighted)
        saturated=all(np.count_nonzero(data.weights[rows])<=2 for rows in active)
        for code, rows in enumerate(solved if saturated else active):''')
scope=orig.__globals__.copy()
exec("from __future__ import annotations\n"+src,scope)
TMLE._projection_leverage=scope['_projection_leverage']
exec(open('scratch/sim.py').read())