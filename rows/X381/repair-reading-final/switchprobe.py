from signalprobe import *
trial(2**-24,7*eps,4,j=3200)
trial(2**-24,7*eps,8,j=3200)
for shift in [1.35e-12,1.4e-12,1.5e-12,1.6e-12]:
    trial(.25,3*eps,shift=shift,binary=False)
