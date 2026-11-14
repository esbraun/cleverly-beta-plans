import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
sub("src/cleverly/estimators/_nuisance.py", "                support=declared_support_bounds(data),\n", "                support=None,\n", count=2)
