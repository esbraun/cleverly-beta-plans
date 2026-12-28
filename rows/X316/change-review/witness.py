"""Mate checks: an arm 0 read that is inside the ordinary limit but flawed must still refuse arm 2."""
import sys; root=sys.argv[1]; sys.path[:0]=[root+'/src',root]
from types import SimpleNamespace as N
import cleverly; assert cleverly.__file__.startswith(root)
from cleverly._design_width import _Candidate,open_regressions
from cleverly._support import Target
from cleverly.longitudinal._node_widths import NodeRatio,NodeWidths
from cleverly.longitudinal.estimator import _FitWidths
def run(lower=False,units=5000.):
    f=tuple(N(regimen=N(label=k),cause=None,horizon=3) for k in('arm2','arm0'))
    nodes=(NodeRatio('outcome','arm2',None,3,3,_Candidate(31,400,'plan_rows',.02)),NodeRatio('outcome','arm2',None,3,3,_Candidate(31,200,'events',.02)),
      NodeRatio('outcome','arm0',None,3,3,_Candidate(31,units,'plan_rows',.02),lower),NodeRatio('outcome','arm0',None,3,3,_Candidate(31,5000.,'events',.02),lower))
    w=_FitWidths(NodeWidths(nodes),{'x':f},'G14.three_arm',False,'',{'x':Target('difference',('2','0'),3)},{'arm2':('2',)*3,'arm0':('0',)*3})
    s=w.scope('x'); return 'open reads',len(open_regressions(w.ratios('x'),'wald','wald',s))
print('good',run(),'lower bound',run(True),'nan units',run(units=float('nan')))
