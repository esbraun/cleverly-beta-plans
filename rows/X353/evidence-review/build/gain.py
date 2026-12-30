from scipy.stats import binom,beta
import numpy as np
k=np.arange(1,736)
low=(2*.005**(1/k)-1)*k/735
print(round(low[62],5),round(binom.pmf(k,735,.085)[low>.085].sum(),4),
      round(beta.ppf(.005,63,673),5))
