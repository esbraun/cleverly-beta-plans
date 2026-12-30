from tests.unit._boundary_node_support import *
from scipy.linalg import norm
w=np.ones(20)
w[0]=1e-180
x=hand_inputs([Group(20,1,.2,.05)], weights=w)
try: hand_loadings(x)
except ZeroDivisionError: print("division by zero")
np.linalg.norm=norm
a=hand_loadings(x)
print(shipped_width(a),half_width(a))
