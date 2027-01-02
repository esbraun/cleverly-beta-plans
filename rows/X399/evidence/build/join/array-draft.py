"""Verify the PAR reduction before wiring it to the new array producer."""
import numpy as np
from cleverly.inference._hidden import _moved_means
for cb,co,ab,ao in (([.4,.2],[.3,.1],[.1,.7],[0,.5]),([],[],[],[]),([.1],[.3],[.1],[0.])):
    B=np.full(len(cb),.4)
    O=np.full(len(cb),.3)
    moved_b,moved_o,_=_moved_means(B,O,*map(np.array,(cb,co,ab,ao)))
    change=(moved_o-moved_b)-(O-B)
    reach=float(np.max(np.abs(change),where=np.isfinite(change),initial=0.))
    expected=max([0.]+[abs((.3-o+y-np.clip(.4-b+x,0.,1.))-(.3-.4)) for b,o,x,y in zip(cb,co,ab,ao)])
    print(len(cb),reach,expected)
    np.testing.assert_allclose(reach,expected,atol=1e-15)
