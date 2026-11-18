import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
sub(D, "            if x1 - x0 > 2.0 * h and x1 - x0 > local:\n", "            if x1 - x0 > 2.0 * h:\n")
