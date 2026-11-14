import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
sub("src/cleverly/estimators/_nuisance.py", "            occupied=occupied,\n            support=support,\n", "            occupied=occupied,\n            support=None,\n")
