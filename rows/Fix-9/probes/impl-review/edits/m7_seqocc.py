import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
sub("src/cleverly/longitudinal/sequential.py", "            occupied = bin_occupancy(grid_values, grid)\n", "            occupied = None\n")
