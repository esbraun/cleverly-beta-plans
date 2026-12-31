from repro import *
warnings.filterwarnings("ignore")
for j,h in enumerate((.5,.95,.99,1.)):
    full=shown=0
    for i in range(40):
        d=law([408006,j,i],p=(.5,h))
        e=total(seeded(d))
        assert e.support.label=="experimental"
        if not ((d.A==d.W)&(d.E2==0)).any():
            full+=1
            shown+=ci(e)!="withheld"
    print(h, (.75+.25*h)**600-.75**600,full,shown,"of 40",flush=True)
