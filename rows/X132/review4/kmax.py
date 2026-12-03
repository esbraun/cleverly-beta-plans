# Does the band's k_max = ceil((B+1)*0.05/(2m)) - 2 agree with the float finding rule
# p = min(1, 2(1+k)/(B+1)) < 0.05/m for every k, over B in [40m, 5000m], m in 1..60?
import math
bad=[]
for m in range(1,61):
    for B in range(40*m, 5000*m+1, 1 if m<5 else 7):
        km=math.ceil((B+1)*0.05/(2*m))-2
        # largest k the float rule calls a finding
        k=km+3
        while k>=0 and not (min(1,2*(1+k)/(B+1))<0.05/m): k-=1
        if k!=km: bad.append((m,B,km,k))
print(len(bad), bad[:8])
