"""Offline tests of tools/merge_pr.py: it merges on a finished green check and on nothing else.

Run with ``python -m unittest discover -s tools -p "test_*.py"`` (the ``plans-check`` job does).
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import merge_pr  # noqa: E402

RUNNING = {"name": "plans-check", "id": 2, "status": "in_progress", "conclusion": None}
GREEN = {"name": "plans-check", "id": 2, "status": "completed", "conclusion": "success"}
OTHER = {"name": "tracker", "id": 9, "status": "completed", "conclusion": "success"}


def ended(conclusion: str, run: int = 2) -> dict[str, Any]:
    return GREEN | {"conclusion": conclusion, "id": run}


class Hub:
    """GitHub, with one list of check runs and one set of pull request fields for each look."""

    def __init__(self, *looks: list[dict[str, Any]], pulls: list[dict[str, Any]] | None = None):
        self.looks, self.pulls = list(looks), list(pulls or [{}])
        self.merged: list[str] = []
        self.refuse = False

    def __call__(self, *arguments: str) -> Any:
        if arguments[0] == "-X":
            if self.refuse:
                return {"merged": False, "message": "Head branch was modified"}
            self.merged.append(arguments[-1])
            return {"merged": True, "sha": "m1"}
        if "check-runs" in arguments[0]:
            return {"check_runs": self.looks.pop(0) if len(self.looks) > 1 else self.looks[0]}
        change = self.pulls.pop(0) if len(self.pulls) > 1 else self.pulls[0]
        base = {"state": "open", "mergeable": True, "head": {"sha": "h1"}, "base": {"ref": "main"}}
        return base | change


def run(hub: Hub, tries: int = 4) -> str:
    return merge_pr.merge(1, hub, lambda _: None, tries)


class MergePr(unittest.TestCase):
    def refused(self, hub: Hub, text: str) -> None:
        with self.assertRaisesRegex(merge_pr.Refused, text):
            run(hub)
        self.assertEqual(hub.merged, [])

    def test_it_waits_and_merges_the_commit_that_was_checked(self) -> None:
        hub = Hub([], [RUNNING], [GREEN])
        self.assertEqual(run(hub), "m1")
        self.assertEqual(hub.merged, ["sha=h1"])

    def test_it_refuses_without_a_finished_check(self) -> None:
        self.refused(Hub([]), "no finished")
        self.refused(Hub([RUNNING]), "no finished")
        self.refused(Hub([OTHER]), "no finished")

    def test_it_refuses_every_other_conclusion(self) -> None:
        for conclusion in ("failure", "cancelled", "skipped", "neutral", "timed_out"):
            self.refused(Hub([ended(conclusion)]), conclusion)

    def test_it_reads_the_newest_run(self) -> None:
        self.refused(Hub([ended("success", 1), ended("failure", 3)]), "failure")
        self.refused(Hub([ended("success", 1), RUNNING]), "no finished")
        self.assertEqual(run(Hub([GREEN, ended("failure", 1)])), "m1")

    def test_it_refuses_a_pull_request_that_moved_or_cannot_merge(self) -> None:
        self.refused(Hub([RUNNING], [GREEN], pulls=[{}, {"head": {"sha": "h2"}}]), "new commit h2")
        self.refused(Hub([GREEN], pulls=[{"mergeable": False}]), "conflict")
        self.refused(Hub([GREEN], pulls=[{"state": "closed", "merged": True}]), "merged already")

    def test_it_reports_a_merge_that_github_refused(self) -> None:
        hub = Hub([GREEN])
        hub.refuse = True
        self.refused(hub, "modified")


if __name__ == "__main__":
    unittest.main()
