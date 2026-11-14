import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
sub("src/cleverly/interventions/joint_density.py", "        support = self.supports[position] if self.supports else None\n", "        support = None\n")
