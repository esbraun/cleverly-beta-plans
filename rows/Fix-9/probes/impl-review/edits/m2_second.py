import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
old = """        work_slope = np.zeros_like(knot)
        work_slope[:, 1:] += work_left * secant
        work_slope[:, :-1] += work_right * secant
"""
new = """        work_slope = np.zeros_like(knot)
        work_slope[:, 1:] += work_left * secant
        work_slope[:, :-1] += work_right * secant
        # MUTATION: an end bin takes the second secant (the next pair inward) when it exists
        lk = work_gap != 0.0
        first = np.zeros_like(knot, bool); first[:, :-1] = lk & ~np.pad(lk, ((0,0),(1,0)))[:, :-1]
        last = np.zeros_like(knot, bool); last[:, 1:] = lk & ~np.pad(lk, ((0,0),(0,1)))[:, 1:]
        sec2_first = np.zeros_like(knot); sec2_first[:, :-2] = np.where(lk[:, 1:], secant[:, 1:], 0.0)
        has2f = np.zeros_like(knot, bool); has2f[:, :-2] = lk[:, 1:]
        sec2_last = np.zeros_like(knot); sec2_last[:, 2:] = np.where(lk[:, :-1], secant[:, :-1], 0.0)
        has2l = np.zeros_like(knot, bool); has2l[:, 2:] = lk[:, :-1]
        work_slope = np.where(first & has2f, sec2_first, work_slope)
        work_slope = np.where(last & has2l, sec2_last, work_slope)
"""
sub(D, old, new)
