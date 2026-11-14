import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
T="tests/unit/test_point_vector_treatment.py"
sub(T, """    singular = (np.abs(left) > 1e15) & (np.abs(right) > 1e15)
    np.testing.assert_allclose(
        left[~singular], right[~singular], rtol=1e-9, atol=1e-9, err_msg=where
    )""", """    bad = ~np.isclose(left, right, rtol=1e-9, atol=1e-9)
    if bad.any(): print('DIFF', where, left[bad][:5], right[bad][:5])
    np.testing.assert_allclose(left, right, rtol=1e-9, atol=1e-9, err_msg=where)""")
