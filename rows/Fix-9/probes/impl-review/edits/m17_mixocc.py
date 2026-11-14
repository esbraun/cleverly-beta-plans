import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
sub("src/cleverly/estimators/_nuisance.py", "            occupied = bin_occupancy(source, np.asarray(grid))\n", "            occupied = None\n")
