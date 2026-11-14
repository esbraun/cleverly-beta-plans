import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
T="tests/unit/test_mtp_atoms.py"
sub(T, "Piece(-INF, 6.2, lambda a, h: a + 0.3", "Piece(-INF, 6.0, lambda a, h: a + 0.3")
sub(T, "                Piece(6.2, INF),\n", "                Piece(6.0, INF),\n")
sub(T, "    assert abs(fit() - oracle) > CAUGHT\n", "    print('GAP', rule, abs(fit() - oracle), CAUGHT)\n    assert abs(fit() - oracle) > CAUGHT\n")
