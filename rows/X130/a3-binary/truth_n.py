import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "truth_real.py")).read().replace("for nn in (1000, 4000):","for nn in (2000,):"))
