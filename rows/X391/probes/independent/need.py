import numpy as np
def ok(m,V,R): return 40000*R*m*m*(m-1)>=8649*(4*R*m+V*(R-1)**2)*(R+m-1)**2
print('smallest rows per fold the plan accepts; R across, V=5,10,20')
for R in (1,1.5,2,2.5,4,10,19,50,100,1000):
    row=[]
    for V in (5,10,20):
        lo,hi=2,10**8
        while lo<hi:
            k=(lo+hi)//2
            if ok(float(k),V,R): hi=k
            else: lo=k+1
        row.append(lo)
    print(R,row,'n needed',[r*v for r,v in zip(row,(5,10,20))])
