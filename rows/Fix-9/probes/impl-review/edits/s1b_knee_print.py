import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
T="tests/unit/test_mtp_atoms.py"
sub(T, "    assert abs(fit() - oracle) > CAUGHT\n", "    print('GAP', rule, abs(fit() - oracle), CAUGHT)\n    assert abs(fit() - oracle) > CAUGHT\n")
