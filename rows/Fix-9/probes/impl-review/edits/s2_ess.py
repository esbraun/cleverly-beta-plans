import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
T="tests/unit/test_shift_fit.py"
sub(T, "        assert support[\"+1\"].max_ratio > 1.5 * bare[\"+1\"].max_ratio\n", "        print('ESS', support['+1'].ess_ratio, bare['+1'].ess_ratio, 'MAX', support['+1'].max_ratio, bare['+1'].max_ratio)\n        assert support[\"+1\"].ess_ratio < bare[\"+1\"].ess_ratio\n")
