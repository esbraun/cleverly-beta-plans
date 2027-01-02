"""Run unit files without using study streams. Invoke before test collection."""

import sys

import pytest

from tests.studies.evidence import seeds


def blocked(*args, **kwargs):
    pytest.skip("registered study keys excluded")


for name in ("replicate_seed", "sample_seed", "draw_replicate", "stream_seed", "reference_seed"):
    setattr(seeds, name, blocked)

excluded = (
    "test_level_pair_whole_family",
    "test_level_pair_reader",
    "test_two_arm_missing_drtmle_matches_the_pre_f4_fit",
    "test_the_tilt_names_every_cause_of_a_descriptive_interval",
    "test_two_estimands_of_different_causes_get_their_own_notes",
)
sys.exit(
    pytest.main(
        ["-q", "-rs", "--tb=short", "-k", "not (" + " or ".join(excluded) + ")", *sys.argv[1:]]
    )
)
