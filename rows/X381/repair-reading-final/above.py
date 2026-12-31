from signalprobe import *
# Balance two binary-exact perturbations across different clusters.
src=inspect.getsource(trial).replace('y[9]+=shift','y[9]+=shift; y[25]-=shift').replace('4*g*(2*a[9]-1)*shift','0')
exec(src.replace('.15*r','.15625*r'))
for shift in (1.09375*2**-40,1.125*2**-40):
 trial(.25,3*eps,shift=shift,binary=False)

