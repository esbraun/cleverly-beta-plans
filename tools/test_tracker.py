"""Offline tests of the row files: PRs on different rows merge cleanly, and nothing is dropped.

Run with ``python -m unittest discover -s tools -p "test_*.py"`` (the ``plans-check`` job does).
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import plans  # noqa: E402
import plans_check  # noqa: E402
import tracker  # noqa: E402

INDEX = ("| completed | row | title | cleverly-tmle PRs | files at |\n| --- | --- | --- | --- | --- |\n"
         "| 2026-11-15 | X320 | Old row | #638 | ec9823b |\n")


def row(title: str, status: str = "S1 queued", owner: str = "none", **extra: str) -> str:
    fields = {"title": title, "status": status, "owner": owner, "next": "go", **extra}
    return tracker.dump({k: [v] for k, v in fields.items()}, "## Log\n\n- 2026-12-01: opened.")


class Repo(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("archive/INDEX.md", INDEX)
        for name in ("X1", "X2", "X10"):
            self.write(f"rows/{name}/row.md", row(f"[Row {name}](scope.md)", priority="S1"))
            self.write(f"rows/{name}/scope.md", f"# {name}\n")
        self.write("queue/84.md", tracker.dump({k: [f"X1 {k}"] for k in tracker.QUEUE_KEYS[0]}))
        for module in (plans, plans_check):
            patcher = unittest.mock.patch.object(module, "ROOT", self.root)
            patcher.start()
            self.addCleanup(patcher.stop)
        for name in ("ids_on_main", "ids_in_open_prs"):
            patcher = unittest.mock.patch.object(plans, name, set)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.git("init", "-q", "-b", "main")
        self.commit("start")

    def write(self, name: str, text: str) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def read(self, name: str) -> str:
        return (self.root / name).read_text(encoding="utf-8")

    def git(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t",
                               "-c", "commit.gpgsign=false", *args], capture_output=True, text=True)

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-q", "-m", message).returncode, 0)

    def merge_both(self, first, second) -> subprocess.CompletedProcess:
        """Run each change on its own branch from main, then merge both into main."""
        for name, change in (("a", first), ("b", second)):
            self.git("checkout", "-q", "-b", name, "main")
            change()
            self.commit(name)
        self.git("checkout", "-q", "main")
        self.assertEqual(self.git("merge", "-q", "--no-edit", "a").returncode, 0)
        return self.git("merge", "--no-edit", "b")


class NoConflicts(Repo):
    def edit(self, name: str) -> None:
        text = self.read(f"rows/{name}/row.md")
        self.write(f"rows/{name}/row.md", text.replace("owner: none", f"owner: thread {name}")
                   + f"- 2026-12-02: {name} claimed.\n")

    def test_two_claims_with_log_lines_merge(self) -> None:
        self.assertEqual(self.merge_both(lambda: self.edit("X1"), lambda: self.edit("X2")).returncode, 0)
        view = tracker.render(self.root)
        for name in ("X1", "X2"):
            self.assertIn(f"thread {name}", view)
            self.assertIn(f"- 2026-12-02: {name} claimed.", view)

    def test_two_closes_merge(self) -> None:
        def close(name: str):
            return lambda: plans.close_row(name, "#1", "2026-12-02", dry_run=False)
        with unittest.mock.patch("builtins.print"):
            self.assertEqual(self.merge_both(close("X1"), close("X2")).returncode, 0)
        self.assertEqual(tracker.open_ids(self.root), {"X10"})
        self.assertEqual([r[1] for r in tracker.closed(self.root)], ["X2", "X1", "X320"])

    def test_two_new_rows_with_one_number_conflict_and_renumber_resolves_it(self) -> None:
        def open_row(title: str):
            return lambda: plans.new_row("X", title, "t")
        with unittest.mock.patch("builtins.print"):
            result = self.merge_both(open_row("first"), open_row("second"))
            self.assertNotEqual(result.returncode, 0)  # never two rows under one number, silently
            self.assertIn("rows/X321/row.md", result.stdout)
            with self.assertRaisesRegex(SystemExit, "merge --abort"):
                plans.renumber("X321", None)
            self.git("merge", "--abort")
            self.git("checkout", "-q", "b")
            plans.renumber("X321", None)
            self.commit("renumber")
            self.git("checkout", "-q", "main")
            self.assertEqual(self.git("merge", "--no-edit", "b").returncode, 0)
        titles = {r.id: r.get("title") for r in tracker.rows(self.root)}
        self.assertEqual((titles["X321"], titles["X322"]), ("first", "second"))
        self.assertIn("X322 opened", self.read("rows/X322/row.md"))


class Views(Repo):
    def test_order_links_and_priority(self) -> None:
        self.write("rows/X2/row.md", row("two", order="7b", fix="1b | X2 | a | b | c"))
        self.write("rows/X1/row.md", row("one", status="S1 queued", priority="S1", fix="1 | X1 | a | b | c"))
        view = tracker.render(self.root)
        self.assertLess(view.index("| 7b | X2"), view.index("| - | X1"))
        self.assertLess(view.index("| 1 | X1"), view.index("| 1b | X2"))
        self.assertIn("[Row X10](rows/X10/scope.md)", view)
        self.assertIn(tracker.BLOB + "rows/X10/scope.md", tracker.absolute(view))

    def test_free_rows_in_priority_order(self) -> None:
        self.write("rows/X1/row.md", row("one", status="S3 EFA-1 fix queued", priority="S3"))
        self.write("rows/X2/row.md", row("two", status="found late", priority="S3.1", owner="none (queued)"))
        self.write("rows/X10/row.md", row("ten", status="queued, waits for Eric"))
        for name, extra in (("X11", {"status": "Parked"}), ("X12", {"owner": "me"}), ("X13", {})):
            self.write(f"rows/{name}/row.md", row(name, **extra))
        self.write("handoffs/batches/C.md", tracker.dump(
            {"area": ["a"], "rows": ["X13"], "shared": ["none"], "owner": ["none"], "status": ["free"]}))
        self.assertEqual(tracker.render_free(self.root).splitlines()[2:], [
            "- S3: X2 two (found late)", "- S3: X1 one", "- Batch C (a): X13",
            "- By the ranked tables: X10 ten (queued, waits for Eric) Next: go"])

    def test_move_links_round_trip(self) -> None:
        text = "[a](rows/X1/scope.md#x) [b](external-review/r.md) [c](https://e.org/x) [d](#y)"
        moved = tracker.move_links(text, "", "rows/X1")
        self.assertIn("[a](scope.md#x) [b](../../external-review/r.md) [c](https://e.org/x) [d](#y)", moved)
        self.assertEqual(tracker.move_links(moved, "rows/X1", ""), text)

    def test_next_ids_count_open_closed_and_taken(self) -> None:
        self.assertEqual(tracker.next_ids(self.root), {"X": "X321", "F": "F44", "Fix-": "Fix-22"})
        self.assertEqual(tracker.next_ids(self.root, {"X330", "F50"})["X"], "X331")

    def test_close_row_keeps_state_queue_and_log(self) -> None:
        self.write("rows/X1/row.md", row("[one](scope.md)", status="was running", order="3"))
        with unittest.mock.patch("builtins.print"):
            plans.close_row("X1", "#9", "2026-12-05", dry_run=False)
        text = self.read("archive/closed/2026-12-05-X1.md")
        for part in ("title: one", "prs: #9", "was running", "- 2026-12-01: opened.", "| 84 | X1 study"):
            self.assertIn(part, text)
        self.assertFalse((self.root / "rows/X1").exists() or (self.root / "queue/84.md").exists())


    def test_a_hold_shows_in_the_status_and_stops_close_row(self) -> None:
        self.write("rows/X1/row.md", row("Row X1", hold="replan first"))
        (record,) = [r for r in tracker.rows(self.root) if r.id == "X1"]
        self.assertEqual(record.problems, [])
        self.assertEqual(tracker.row_cells(record)[2], "ON HOLD (replan first). S1 queued")
        with self.assertRaisesRegex(SystemExit, "X1 is on hold: replan first"):
            plans.close_row("X1", "", "2026-12-05", dry_run=False)

    def test_close_row_stops_at_a_relative_link(self) -> None:
        self.write("handoffs/batches/B.md", "see [scope](../../rows/X1/scope.md#a)\n")
        with unittest.mock.patch("builtins.print"), self.assertRaisesRegex(SystemExit, "stopped"):
            plans.close_row("X1", "", "2026-12-05", dry_run=False)
        self.assertTrue((self.root / "rows/X1/scope.md").exists())

    def test_reopened_row_can_close_again_the_same_day(self) -> None:
        with unittest.mock.patch("builtins.print"):
            for _ in range(2):
                plans.close_row("X2", "", "2026-12-05", dry_run=False)
                plans.new_row("X2", "again", "t")
        self.assertIn("X2 reopened", self.read("rows/X2/row.md"))
        self.assertEqual([r[1] for r in tracker.closed(self.root)], ["X2", "X2", "X320"])

    def test_renumber_refuses_a_closed_number(self) -> None:
        with self.assertRaisesRegex(SystemExit, "closed row"):
            plans.renumber("X1", "X320")

    def test_odd_ids_are_refused(self) -> None:
        for bad in ("x9", "X 9", "../X9", "X1"):
            with self.assertRaises(SystemExit):
                plans.new_row(bad, "t", "t")


class Checker(Repo):
    def messages(self) -> str:
        return "\n".join(f"{f.path}: {f.message}" for f in plans_check.check_tracker(self.root)
                         + plans_check.check_index(self.root) if f.level == "error")

    def setUp(self) -> None:
        super().setUp()
        self.write("TRACKER.md", "# Tracker\n\n| to change | edit |\n| --- | --- |\n| a row | x |\n")
        patcher = unittest.mock.patch.object(plans_check, "FROZEN_INDEX_ROWS", 1)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_clean(self) -> None:
        self.assertEqual(self.messages(), "")

    def test_preflight_names_bad_encoding_and_still_checks_other_files(self) -> None:
        (self.root / "rows/X1/row.md").write_bytes(b"bad \xa7")
        self.write("guide/one.md", "[link](two.md#missing)")
        (self.root / "guide/two.md").write_bytes(b"\xff")
        self.write("rows/X2/row.md", row("t") + "x" * 8001)
        self.write("queue/84.md", tracker.dump({k: ["v"] for k in tracker.QUEUE_KEYS[0]}) + "extra\n")
        self.write("rows/X10/row.md", row("t").replace("next: go", "next: go\nnext: go"))
        self.write("guide/big.md", "x" * 32001)
        findings = plans_check.run(self.root)
        for path, why in (("rows/X1/row.md", "invalid UTF-8 at byte 4"),
                          ("guide/two.md", "invalid UTF-8 at byte 0"),
                          ("rows/X2/row.md", "over the 8,000 budget"),
                          ("guide/big.md", "over the 32,000 budget"),
                          ("queue/84.md", "nothing may follow"),
                          ("rows/X10/row.md", "appears twice")):
            self.assertTrue(any(f.path == path and why in f.message and f.level == "error"
                                for f in findings), (path, why, findings))

    def test_index_verifies_commit_type_and_names_the_missing_commit(self) -> None:
        head = self.git("rev-parse", "HEAD").stdout.strip()
        blob = self.git("rev-parse", "HEAD:rows/X1/row.md").stdout.strip()
        for name, missing in ((head, False), (head[:10], False), (blob, True), ("0" * 40, True)):
            self.write("archive/INDEX.md", INDEX.replace("ec9823b", name))
            warnings = [f.message for f in plans_check.check_index(self.root) if f.level == "warning"]
            self.assertEqual(bool(warnings), missing, (name, warnings))
            if missing:
                self.assertIn(name, warnings[0])

    def test_old_style_edits_are_refused(self) -> None:
        for line in ("| 190 | X207 title | s | o | n |", "- 2026-12-22: X207 claimed.",
                     "| 84 | X6 / boot | b | c | d | e | queued |", "| S1.5 | X207 | a |",
                     "| X313 | t |", "| Fix-22 | t |", "Next free: **X9**.", "* 2026-12-22: X1 done", "<<<<<<< HEAD"):
            self.write("TRACKER.md", f"# Tracker\n\n{line}\n")
            self.assertIn("rows/<ID>/row.md", self.messages(), line)
        self.write("TRACKER.md", "# Tracker\n")
        self.write("handoffs/batches.md", "| C | area | X1 | none | me | busy |\n")
        self.assertIn("handoffs/batches.md:1", self.messages())
        self.write("handoffs/batches.md", "")
        self.write("archive/INDEX.md", INDEX + "| 2026-12-22 | X9 | t | #1 | ec9823b |\n")
        self.assertIn("frozen", self.messages())

    def test_broken_row_files_are_named(self) -> None:
        for text, want in (("no header\n", "must start with"),
                           (row("t").replace("owner: none\n", ""), "missing `owner:`"),
                           (row("t", stats="x"), "unknown key `stats:`"),
                           (row("t", fix="1 | X1 | a"), "needs 5 cells"),
                           (row("t", status="a | b"), "bare `|`"),
                           (row("t") + "  more detail\n", "one entry"),
                           (row("t") + "=======\n", "one entry"),
                           (row("t", priority="high"), "S1 to S4"),
                           (row("t", status="merged #3"), "reads finished")):
            self.write("rows/X1/row.md", text)
            self.assertIn(want, self.messages())

    def test_open_row_under_a_closed_number_is_refused(self) -> None:
        self.write("archive/closed/2026-12-05-X1.md", tracker.dump(
            {k: ["X1"] for k in tracker.CLOSED_KEYS[0]}))
        self.assertIn("belongs to a closed row", self.messages())
        self.write("rows/X1/row.md", row("t") + "- 2026-12-06: X1 reopened.\n")
        self.assertEqual(self.messages(), "")

    def test_folder_without_row_file_is_refused(self) -> None:
        (self.root / "rows/X2/row.md").unlink()
        files = plans_check.tracked_or_present(self.root)
        found = plans_check.check_folders(self.root, files, tracker.open_ids(self.root))
        self.assertIn("rows/X2/", {f.path for f in found})


if __name__ == "__main__":
    unittest.main()
