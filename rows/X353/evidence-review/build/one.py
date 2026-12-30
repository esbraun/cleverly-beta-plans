from tests.unit._boundary_node_support import *
from cleverly.longitudinal.sequential import BoundaryCell
w=np.repeat([50.,50/99],[100,9900])
for order in [np.ones(w.size),w]:
    cell=BoundaryCell(2,w>0,0,order=order,mass=w)
    a=loadings_of(np.ones((len(w),2)),[cell],w)
    print(*(round(x,6) for x in
            (a.nodes[0].reach,shipped_width(a),half_width(a),.5*.02,.98**100)))
