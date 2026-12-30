from tests.unit._boundary_node_support import *
from cleverly.inference.node_variance import NodeVariance,analytic_decision_variance
from cleverly.inference.unseen_history import UnseenShift,UnseenShifts
a=hand_loadings(hand_inputs([Group(1000,1,.2,.01)]))
for i in range(1,200):
    v=NodeVariance(a,np.ones(1),i/1e6)
    old=v.influence_variance+v.decision_variance
    new=analytic_decision_variance(v.variance,v)
    shift=.5*np.sqrt(old)
    s=UnseenShift(UnseenShifts(('x',),np.array([shift])),np.ones(1))
    if s.withholds(old)!=s.withholds(new):
        print(i,old,new,float(shift),s.withholds(old),s.withholds(new))
        break
