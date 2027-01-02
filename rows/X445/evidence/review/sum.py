import numpy as np,sys
G=[(1,.01),(1,.1),(1,-.1),(1,.3),(.7,.3),(.5,.5),(1,-.5),(1,-.99),(.1,.9)]
x=np.vstack([np.load(f'out{sys.argv[1]}_{k}.npy') for k in range(4)]);m=x.mean(0);print(len(x),'level',m[:2],'ate',m[-3:-1])
for j,g in enumerate(G): print(g,*['%.3f/%.4f'%(m[2+6*j+2*i],m[3+6*j+2*i]) for i in range(3)])
