import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
sub(D, "    active = np.asarray(occupied, dtype=bool)[None, :] & supported & (projected > floor)\n",
       "    active = np.ones_like(np.asarray(occupied, dtype=bool))[None, :] & supported & (projected > floor)\n")
