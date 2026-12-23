# exact pass probabilities: positive passes when CP99 lower >= .94; Wald control passes when CP99 upper < .945
import numpy as np
from scipy.stats import beta,binom
def lo(x,R): return beta.ppf(.005,x,R-x+1)
def up(x,R): return beta.ppf(.995,x+1,R-x)
for R in(16000,24000,32000):
    x=np.arange(int(.9*R),int(.98*R)); a=x[lo(x,R)>=.94][0]; b=x[up(x,R)<.945][-1]
    print(R,'need hits >=',a,round(a/R,5),{p:round(float(binom.sf(a-1,R,p)),4) for p in(.94,.945,.946,.947,.948,.949,.954)},'wald control hits <=',b,round(b/R,5),{p:round(float(binom.cdf(b,R,p)),4) for p in(.933,.935,.937,.939,.95)})
