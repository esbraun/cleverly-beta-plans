import numpy as np
e=np.finfo(float).eps
a=99.1+1.1+.1; b=100.3
print("raw gap",a-b,"8eps*M(fit)",[8*e*m for m in (110,300,1000)])
lo,hi=100,1000
s=(np.array([a,b])-lo)/(hi-lo)
for m in (105,110,130,200,500): print("largest outcome",m,"scaled gap",np.ptp(s),"8 eps * largest scaled",8*e*(m-lo)/(hi-lo),"mutation 'read the scaled step' still flags it:",np.ptp(s)<=8*e*(m-lo)/(hi-lo))
