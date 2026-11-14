import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
sub(D, "    need = min(TAIL_ROWS, _count(ordered, lower, higher))\n", "    need = min(1, _count(ordered, lower, higher))\n")
