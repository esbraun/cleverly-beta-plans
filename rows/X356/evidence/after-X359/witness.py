"""Fixed witnesses for the red test: law score, continuous, 1,000 rows, in sample, seeds 1 to 10. Move of the slope between a modifier at 0 +- 1 (centred) and 98.2 +- 0.9, in SE, by seed, on the user's columns and on the orthonormal ones."""
import warnings,numpy as np;warnings.simplefilter("ignore")
from multiprocessing import Pool
import after359 as X
def go(t):
    k,s=t;o=X.go(("score","continuous",k,1000,s,["centred","tempF"],["user","gs"]));b=lambda w,c:o[w,c][0][1];return [abs(b(w,"centred")-b(w,"tempF"))/o[w,"centred"][1][1] for w in("user","gs")]
if __name__=="__main__":
    for k in("tree","hgb"):
        with Pool(4) as p: r=np.array(p.map(go,[(k,s) for s in range(1,11)]))
        print(k,"user",r[:,0].round(3),"orthonormal max",f"{r[:,1].max():.0e}")
