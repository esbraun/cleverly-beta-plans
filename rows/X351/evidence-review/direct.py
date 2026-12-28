"""tiny_weight.py with the score summed in the whitened basis (math.fsum) in place of whitening a summed raw score.
python direct.py [floor]"""
import pathlib,sys;sys.path[:0]=["../evidence"]
src=(pathlib.Path(__file__).parent/"../evidence/tiny_weight.py").read_text()
old="sc=lambda c,T:T.T@(H.T@(w*(y-c.observed))/n)"
assert old in src
new="WH={id(TA):H@TA,id(TG):H@TG};sc=lambda c,T:np.array([math.fsum(v) for v in (WH[id(T)]*(w*(y-c.observed))[:,None]).T])/n"
exec(compile("import math\n"+src.replace(old,new),"direct","exec"))
