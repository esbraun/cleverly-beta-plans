"""tiny_weight.py with the score summed as the library does it, by row contributions."""
import pathlib,sys;sys.path[:0]=["../evidence"]
src=(pathlib.Path(__file__).parent/"../evidence/tiny_weight.py").read_text()
old="(H.T@(w*(y-c.observed))/n)"
assert old in src
exec(compile(src.replace(old,"((w*(y-c.observed))[:,None]*H).mean(0)"),"means","exec"))
