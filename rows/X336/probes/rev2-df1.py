"""How often does nu_c show an interval at few units, and how does it cover? thin levels at 3..6 units, layouts"""
from ex import *
rng=np.random.default_rng(1); per=np.full(J,8); psu=np.repeat(np.arange(J),per); n=psu.size; w=np.ones(n)
for nm,u,k,H in (("3 apart",[0,2,4],"JKn",2),("3: pair+1",[0,1,2],"JKn",2),("3 JK1",[0,1,2],"JK1",2),("4 two pairs",[0,1,2,3],"JKn",2),("2 apart",[0,2],"JKn",2),("2 JK1",[0,1],"JK1",2)):
    v=np.isin(psu,u)*1.; go(nm,np.column_stack([np.ones(n),v]),w,psu,k,H)
