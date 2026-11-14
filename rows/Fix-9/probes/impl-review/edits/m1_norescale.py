import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
sub(D, "    shift = np.where(np.isfinite(shift), shift, 0.0)\n", "    shift = np.where(np.isfinite(shift), shift, 0.0) * 0.0\n")
