"""check_model: size of the spurious term when only the structural curve is corrected."""
import numpy as np
for K in (6,10,20):
    r=(1-1/K)**-.5
    print(K,'Var(c*s - s)/Var(s) for coinciding curves',round((r-1)**2,5),'vs RANK_FLOOR 1e-6')
for n in (500,2000): print('dense n',n,'(share 1/n)',((1-1/n)**-.5-1)**2)
