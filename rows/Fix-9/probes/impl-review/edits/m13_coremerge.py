import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
# the floor may remove a core edge: merge across core bins by dropping core edges whose bin holds < TAIL_ROWS
sub(D, "    return np.asarray(np.unique(np.asarray(out, dtype=float)), dtype=float)\n",
"""    edges = np.unique(np.asarray(out, dtype=float))
    counts = np.histogram(a, edges)[0]
    keep = [edges[0]]
    run = 0
    for c, x in zip(counts, edges[1:]):
        run += c
        if run >= TAIL_ROWS or x == edges[-1]:
            keep.append(x); run = 0
    return np.asarray(keep, dtype=float)
""")
