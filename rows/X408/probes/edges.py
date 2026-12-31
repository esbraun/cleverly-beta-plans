from routes import *
from span import decide
# A contribution per cell, time grid spacings early and final.
seen=np.ones((2,2),bool)
for units in (1e-9,1.,1e9):
    for b in (0.,.5,.999998,.9999995,1.,2.):
        g=[((True,seen),j,h,units*w) for j in range(2) for h,w in ((1,b),(2,1.))]
        assert decide([g])==(b<.999999)
        print(units,b,decide([g]))
single=seeded(d,msm=sat,horizons=[2],reference=None)
keys=[k for k in single.estimates if "risk" in k]
for slope in (np.array([1.,1.]),np.array([1.,-1.])):
    e=single.contrast(lambda x:float(x@slope),keys,gradient=lambda x:slope)
    print(slope,line(e))
r=seeded(law(408020,p=(1.,),q=(.2,)),restricted_horizons=(2,))
print("stored1",line(r.rmst("rule",2)),line(loads(dumps(r)).rmst("rule",2)))
# One positive survivor in the control, with both totals nearly deterministic.
z=law(408021,p=(.5,1.),q=(.1,1.))
j=z.index[(z.W==1)&(z.A==0)&(z.E1==0)][0]
z.loc[j,["P2","Q2","E2"]]=0
r=seeded(z)
print("one ctl survivor",line(r.contrast(lambda x:x.sum(),[f"ate_regimen[rule vs ctl, {c} @ t=2]" for c in "PQ"])))
print("same draw",line(total(r)))
