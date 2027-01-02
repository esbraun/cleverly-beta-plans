from screen import *
# The only possible nontrivial empty treated prefix is W=1 (two W values,
# main group observed). Retain production BASE, compare D increment with
# the increment evaluated at the true risk instead of 0 and 1.
src=inspect.getsource(H._risk_moves).replace('target = risk[:, None]', 'target = np.where(empty[both], .9, risk)[:,None]')
exec('from __future__ import annotations\n'+src,vars(H))
m.TMLE._calibration_shifts=lambda *a,**kw:{}
a=np.load(out/'small12-0.npz')['a'][:,4]
r=np.array([one('small12',i)[4] for i in range(50)])
# after changing targets, the comparator needs the unchanged BASE minimum
low=np.minimum(a[:,4],r[:,12])
high=np.maximum(a[:,5],r[:,13])
print('original, D, oracle union',*[sum((l<=a[:,0])&(h>=a[:,0])) for l,h in [(a[:,4],a[:,5]),(a[:,12],a[:,13]),(low,high)]])
print('empty',a[:,2].sum(),'oracle rescues',np.where((a[:,5]<a[:,0])&(high>=a[:,0]))[0])
