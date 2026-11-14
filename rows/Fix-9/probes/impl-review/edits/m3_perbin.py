import sys; sys.path.insert(0, "/tmp/claude-0/fix9-ir/edits"); from _lib import *
old = """            "slope_left": np.where(linked_left, secant_left, secant_right),
            "slope_right": np.where(linked_right, secant_right, secant_left),"""
new = """            "slope_left": np.where(linked_left & linked_right, 0.5 * (secant_left + secant_right), np.where(linked_left, secant_left, secant_right)),
            "slope_right": np.where(linked_left & linked_right, 0.5 * (secant_left + secant_right), np.where(linked_right, secant_right, secant_left)),"""
sub(D, old, new)
