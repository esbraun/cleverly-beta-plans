"""B/SE in the laws of the earlier findings (outcome SD and mean SE read from the fits)."""
import sys; sys.path.insert(0,"/tmp/x336")
import numpy as np
# binary law of law.py: S=1 on half the rows, 1 untreated or a constant arm; ATE about .16; SE of rd about .02 to .05
for name,P,w,R,se in (("finding 3: binary Y, half the rows",.5,2*(1-.16),1,.05),("finding 3, 60 of 2000 rows",.03,2*(1-.13),1,.012),("two binary scores, joint cell",.25,2.,1.2,.067),("three values, top one",1/3,2*(1-.6),1.2,.05),("review 2 N2, S beside a continuous score",.5,2*(1-.6),1.1,.037),("rare: 3 of 2000",.0015,2*(1-.3),1.15,.019)):
    print(name,"B/SE %.2f"%(R*P*w/se))
