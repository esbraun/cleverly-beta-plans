"""Run python -B -m unittest test_shard_push here. No network or real pushes."""
from argparse import Namespace
import shutil
import subprocess
import unittest
from unittest.mock import patch

import shard_push as publisher
import shard_backup as b
import test_shard_backup as fixtures


class Push(unittest.TestCase):
    def setUp(self):
        fixture = self.fixture = fixtures.Backup()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.ref["identity"].update(index=1, total=2)
        fixture.stamp(False)
        ref = fixture.base / "reference.json"
        ref.write_bytes(b.encode(fixture.ref))
        self.root = fixture.base / "plans"
        self.root.mkdir()
        self.prefix = "rows/X314/shard-data/1-of-2"
        self.branch = "codex/x314-s1-of-2-ckpt"
        self.git("init", "-b", self.branch)
        self.git("config", "user.name", "fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("remote", "add", "origin", "dummy")
        (self.root / ".gitattributes").write_bytes(b"* text=auto eol=lf\n")
        self.git("add", ".gitattributes")
        self.git("commit", "-m", "base")
        self.git("sparse-checkout", "set", "--cone", self.prefix)
        first = fixture.capture()
        self.args = Namespace(worktree=self.root, ref=ref, ref_sha=b.digest(ref.read_bytes()),
                              tip="root", parent=self.git("rev-parse", "HEAD").decode().strip(),
                              download=fixture.private / first, next=first)
        self.remote = None
        self.attempts = 0
        self.fail = False
        self.advance = True
        run = subprocess.run

        def fake(cmd, **kwargs):
            if cmd[2] == "ls-remote":
                resp = f"{self.remote}\trefs/heads/{self.branch}\n" if self.remote else ""
                return subprocess.CompletedProcess(cmd, 0, stdout=resp.encode())
            if cmd[2] == "push":
                self.attempts += 1
                self.assertEqual(cmd[3:-1], ["--no-follow-tags", "--recurse-submodules=no", "origin"])
                oid, branch = cmd[-1].split(":")
                self.assertEqual(branch, f"refs/heads/{self.branch}")
                if self.fail:
                    raise subprocess.CalledProcessError(1, cmd)
                if self.advance:
                    self.remote = oid
                return subprocess.CompletedProcess(cmd, 0, stdout=b"")
            return run(cmd, **kwargs)

        for item in (patch.object(subprocess, "run", fake), patch.object(publisher, "ORIGINS", {"dummy"})):
            item.start()
            self.addCleanup(item.stop)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, stderr=subprocess.PIPE)

    def test_interrupted_push_replay_and_increment(self):
        self.fail = True
        with self.assertRaises(subprocess.CalledProcessError):
            publisher.publish(self.args)
        self.fail = False
        first = publisher.publish(self.args)
        self.assertEqual(first, publisher.publish(self.args))
        self.assertEqual(self.attempts, 2)
        self.assertEqual(self.remote, first["commit"])
        self.fixture.files[1].write_bytes(fixtures.outcome(b"\r\n\x00"))
        second = self.fixture.capture(first["tip"])
        self.args.tip, self.args.parent = first["tip"], self.remote
        self.args.next, self.args.download = second, self.fixture.private / second
        self.assertEqual(publisher.publish(self.args)["completed"], 2)
        paths = self.git("ls-tree", "-r", "--name-only", "HEAD", "--", self.prefix).decode()
        self.assertEqual(len(paths.splitlines()), 4)
        for tip in (self.args.tip, second):
            for name in ("receipt.json", "000000.bin"):
                self.assertEqual(self.git("show", f"HEAD:{self.prefix}/{tip}/{name}"),
                                 (self.fixture.private / tip / name).read_bytes())

    def test_staging_changed_bytes(self):
        run = subprocess.run

        def mutate(cmd, **kwargs):
            result = run(cmd, **kwargs)
            if cmd[2] == "add":
                path = f"{self.prefix}/{self.args.next}/000000.bin"
                (self.root / path).write_bytes(b"changed")
                run(["git", "add", "--", path], **kwargs)
            return result

        with patch.object(subprocess, "run", mutate), self.assertRaisesRegex(ValueError, "bytes"):
            publisher.publish(self.args)
        self.assertEqual(self.git("rev-parse", "HEAD").decode().strip(), self.args.parent)
        self.assertEqual(self.attempts, 0)

    def test_private_inputs_in_another_checkout(self):
        other = self.fixture.base / "other"
        self.git("init", str(other))
        ref = shutil.copyfile(self.args.ref, other / "reference.json")
        download = shutil.copytree(self.args.download, other / self.args.next)
        for key, path in (("ref", ref), ("download", download)):
            with self.subTest(key=key), patch.object(self.args, key, path):
                with self.assertRaisesRegex(ValueError, "^private input in checkout$"):
                    publisher.publish(self.args)
                self.assertEqual(self.attempts, 0)

    def test_success_without_remote_update(self):
        self.advance = False
        with self.assertRaisesRegex(ValueError, "^checkpoint push unconfirmed$"):
            publisher.publish(self.args)
        self.assertIsNone(self.remote)
        self.assertEqual(self.attempts, 1)
        local = self.git("rev-parse", "HEAD").decode().strip()
        self.assertNotEqual(local, self.args.parent)
        self.advance = True
        self.assertEqual(publisher.publish(self.args)["commit"], local)
        self.assertEqual(self.remote, local)
        self.assertEqual(self.attempts, 2)

    def test_fail_closed(self):
        args = self.args
        for key, bad in (("ref_sha", "a"*64), ("next", "b"*64), ("tip", args.next)):
            with patch.object(args, key, bad), self.assertRaises((ValueError, OSError)):
                publisher.publish(args)
        self.remote = "a"*40
        with self.assertRaises(ValueError):
            publisher.publish(args)
        self.remote = None
        self.fixture.files[0].write_bytes(fixtures.outcome(b"test", {"failure": "private"}))
        args.next = self.fixture.capture()
        args.download = self.fixture.private / args.next
        with self.assertRaisesRegex(ValueError, "private-only"):
            publisher.publish(args)
        (self.root / "unrelated").write_bytes(b"private")
        self.git("add", "unrelated")
        with self.assertRaisesRegex(ValueError, "dirty"):
            publisher.publish(args)
        self.assertEqual(self.attempts, 0)
        self.assertFalse((self.root / self.prefix).exists())
