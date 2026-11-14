import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
sub("src/cleverly/longitudinal/sequential.py", "    support = None if declared is None or ratio != \"density\" else declared.bounds(frame, data.n)\n", "    support = None\n")
