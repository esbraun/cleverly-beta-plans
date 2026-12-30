import cover,canon as C,numpy as np
old=C.canon
src=open(cover.__file__).read().split("if __name__")[0]
src=src.replace("random_state=0",'guard=("g",),random_state=0')
src=src.replace('("raw","canon","tmle")','("canon",)')
src=src.replace("o[b]=",
    "print(next(iter(z.fluctuations.values())).reduction.exit_reason);o[b]=")
for digits in ("10","None"):
    exec(src.replace("DIGITS=10","DIGITS="+digits))
    C.canon=old
    a=go(("linear",600,19))[1]["canon"]
    R=np.array([[1,0,0],[0,2**-.5,2**-.5],
                [0,-2**-.5,2**-.5]])
    C.canon=lambda x,w:old(x,w)@R
    b=go(("linear",600,19))[1]["canon"]
    print(a,b,abs(a-b)/np.tile(a[3:],2))
