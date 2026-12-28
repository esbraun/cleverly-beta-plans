"""Decision fixtures only. No fit or frozen evidence."""

import math

from movement_rule import disposition

SMALL = [(0.01, 0.028), (0.02, 0.042)]
FREE = ("free", 0, 1, False)
HELD = ("interior", 2, 6e-10, False)


def test_review_five_caps():
    for zero in ("blocked", "nonpositive"):
        blocks = [(zero, 1, 0, True), HELD, ("interior", 22, 4e-4, False)]
        assert disposition(blocks, SMALL) == "movement_limit"
    assert disposition([FREE], SMALL) == "free_cap"
    assert disposition([FREE, HELD], SMALL) is None


def test_contact_or_rounding_is_insufficient():
    for block in (
        ("wall", 2, 1, False),
        ("rounded_identity", 1, 0, True),
        ("interior", 0, 0.01, False),
        ("blocked", 1, 0, False),
        ("free", 1, 1, False),
    ):
        assert disposition([block], SMALL) is None


def test_both_dispositions_need_every_share():
    for block in (FREE, HELD):
        assert disposition([block], [(0.1, 0.1)])
        assert disposition([block], []) is None
        for bad in (None, math.nan, math.inf, math.nextafter(0.1, 1)):
            assert disposition([block], SMALL + [(0, bad)]) is None
            assert disposition([block], SMALL + [(bad, 0.01)]) is None
