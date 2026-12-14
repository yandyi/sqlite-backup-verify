import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from snapshot import snapshot, validate


class SnapshotTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.src = self.root / "源.db"
        with closing(sqlite3.connect(self.src)) as db:
            db.executescript("CREATE TABLE t(x); INSERT INTO t VALUES (42);")

    def test_copy(self):
        result = snapshot(self.src, self.root)
        validate(result)
        with closing(sqlite3.connect(result / "snapshot.db")) as db:
            self.assertEqual(db.execute("SELECT x FROM t").fetchone(), (42,))
        self.assertNotEqual(result, snapshot(self.src, self.root))

    def test_modified(self):
        result = snapshot(self.src, self.root)
        (result / "snapshot.db").write_bytes(b"bad")
        with self.assertRaises(ValueError):
            validate(result)

    def test_missing(self):
        with self.assertRaises(ValueError):
            snapshot(self.root / "missing", self.root)
