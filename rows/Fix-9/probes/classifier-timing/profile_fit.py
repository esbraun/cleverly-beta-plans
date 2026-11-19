"""cProfile one fit of timing.py on the tree first on sys.path; writes <out>.prof and prints top functions."""
import cProfile, pstats, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timing
kind, out = sys.argv[1], sys.argv[2]
fn = {"point": timing.point, "seq": timing.seq}[kind]
cProfile.run("fn()", out + ".prof")
st = pstats.Stats(out + ".prof")
st.sort_stats("cumulative").print_stats(45)
st.sort_stats("tottime").print_stats(25)
