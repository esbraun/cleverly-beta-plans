"""Offline checks for placement and aggregate VM reservations."""
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import json

from study_vm import CAP, RATE, main, reserve, settle, wave


class StudyVMTest(unittest.TestCase):
    def test_waves_keep_driver_indices(self):
        a = wave("row-a", 6, [1, 2, 3])
        b = wave("row-a", 6, [4, 5, 6])
        self.assertEqual(a + b, [f"study-row-a-s{i}-of-6" for i in range(1, 7)])
        self.assertEqual(wave("row-b", 1, None), ["study-row-b-s1-of-1"])

    def test_bad_wave(self):
        for indices in (None, [], [1, 1], [0], [7], [1, 2, 3, 4]):
            with self.subTest(indices=indices), self.assertRaises(ValueError):
                wave("row", 6, indices)
        with self.assertRaises(ValueError):
            wave("../x", 2, None)

    def test_budget_is_for_whole_wave(self):
        names = wave("row", 3, None)
        full = int(CAP / RATE)
        old = {"previous": {"p": full}, "current": {"other": full - 36}}
        new, left = reserve(old, "current", names, 12)
        self.assertTrue(0 <= left < RATE)
        self.assertEqual(new["previous"], old["previous"])
        self.assertEqual(old["current"], {"other": full - 36})
        with self.assertRaisesRegex(ValueError, "Ask Eric"):
            reserve({"current": {"other": full - 35}}, "current", names, 12)

    def test_settle_charges_run_time(self):
        def op(kind, name, hour, **extra):
            return dict(operationType=kind, targetLink=f"x/instances/{name}", status="DONE",
                        insertTime=f"2026-12-01T{hour:02}:00:00-08:00", **extra)

        ops = [op("insert", "done", 1), op("delete", "done", 3), op("insert", "up", 1),
               op("insert", "refused", 1, error={"errors": []}),
               op("insert", "spot", 1), op("compute.instances.preempted", "spot", 2),
               op("insert", "failed-delete", 1), op("delete", "failed-delete", 2, error={"errors": []})]
        entries = {"done": 7, "spot": 7, "up": 7, "refused": 7, "failed-delete": 7, "no-record": 7}
        got = settle(entries, ops, {"up"})
        self.assertEqual(got, {"done": 2, "spot": 1, "up": 7, "refused": 0, "failed-delete": 7, "no-record": 7})
        self.assertEqual(settle(got, ops, {"up"}), got)
        self.assertEqual(settle(got, [], {"up"}), got)

    def test_no_duplicate_or_unbounded_launch(self):
        for hours in (0, 13):
            with self.assertRaises(ValueError):
                reserve({}, "current", ["a"], hours)
        with self.assertRaises(ValueError):
            reserve({"current": {"a": 1}}, "current", ["a", "b"], 1)

    def test_cli_fails_closed(self):
        for scenario in ("blocked", "preview", "race", "late-lock", "launch"):
            with self.subTest(scenario=scenario):
                self.check_cli(scenario)

    def check_cli(self, scenario):
        calls = []

        def fake(cmd, **kwargs):
            args = cmd[4:]
            calls.append(args)
            out = ""
            code = 0
            if args[:2] == ["storage", "ls"]:
                out = "ctrl/reservations.json"
                if scenario == "blocked" or (scenario == "late-lock" and len(calls) > 1):
                    out += "\nctrl/blocked-month"
            elif args[:2] == ["compute", "instance-templates"]:
                out = "123"
            elif args[:2] == ["storage", "objects"]:
                out = "27"
            elif args[:2] == ["storage", "cat"]:
                self.assertEqual(args[2], "ctrl/reservations.json#27")
                out = "{}"
            elif args[:2] == ["storage", "cp"]:
                self.assertIn("--if-generation-match=27", args)
                self.assertEqual(sum(json.loads(Path(args[2]).read_text())["month"].values()), 6)
                code = int(scenario == "race")
            elif args[:3] == ["compute", "operations", "list"]:
                out = "[]"
            elif args[:3] == ["compute", "instances", "list"]:
                out = ""
            elif args[:3] == ["compute", "instances", "create"]:
                self.assertEqual(args[3:5], wave("row", 2, None))
                self.assertIn("--max-run-duration=3h", args)
                self.assertIn("--instance-termination-action=DELETE", args)
            else:
                self.fail(args)
            return CompletedProcess(cmd, code, out, "")

        argv = ["study_vm", "row", "--hours", "3", "--shards", "2"]
        if scenario != "preview":
            argv.append("--launch")
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "config"
            path.write_text(json.dumps(dict(configuration="test", project="example", zone="zone",
                                            template="vm", template_id="123", controls="ctrl", artifacts="out")))
            with (patch.dict("os.environ", TMLE_VM_SETTINGS=str(path)), patch("sys.argv", argv),
                  patch("study_vm.period", return_value="month"), patch("shutil.which", return_value="cli"),
                  patch("subprocess.run", side_effect=fake), patch("builtins.print")):
                if scenario in ("blocked", "late-lock", "race"):
                    with self.assertRaises(SystemExit):
                        main()
                else:
                    main()
        self.assertEqual(any(a[:2] == ["storage", "cp"] for a in calls), scenario not in ("blocked", "preview"))
        self.assertEqual(any(a[:3] == ["compute", "instances", "create"] for a in calls), scenario == "launch")
