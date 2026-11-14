import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
sub(D, "        knot = work_level - _phi(work_slope * work_width)\n", "        knot = work_level - 0.0 * _phi(work_slope * work_width)\n")
sub(D, "    knot = np.where(active, level - _phi(slope * width), 0.0)\n", "    knot = np.where(active, level, 0.0)\n")
