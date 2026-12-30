from tests.unit.test_boundary_node_mass import _routed,LATE
from cleverly.estimators.serialize import dumps,loads
x=_routed('plain')
a=x[LATE].node.loadings
object.__setattr__(a,'loadings',a.decision)
object.__delattr__(a,'decision')
y=loads(dumps(x))
try: y.contrast(lambda p:p[0],[LATE])
except AttributeError as e: print(e)
b=y[LATE].node.loadings
object.__setattr__(b,'decision',b.loadings)
print(y.contrast(lambda p:p[0],[LATE]).inference)
