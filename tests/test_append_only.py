"""Append-only ledger tests: historical observations are immutable at the DB layer.

A paper hospital chart allows appending a correction line, never erasing one.
The BEFORE DELETE / BEFORE UPDATE triggers in core.connect enforce this no
matter who issues the statement — the agent, the CLI, the server, or a bug.
"""
import unittest
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

from core import confirm, connect  # noqa: E402


class AppendOnlyLedgerTests(unittest.TestCase):
    def setUp(self):
        self.conn = connect(Path(tempfile.mkdtemp()) / "append_only.sqlite3")

    def test_delete_is_blocked(self):
        confirm(self.conn, 200, "Log 200 ml water", "11111111-0000-0000-0000-000000000001")
        with self.assertRaisesRegex(Exception, "APPEND_ONLY_VIOLATION"):
            self.conn.execute("DELETE FROM observations")

    def test_update_is_blocked(self):
        confirm(self.conn, 200, "Log 200 ml water", "11111111-0000-0000-0000-000000000002")
        with self.assertRaisesRegex(Exception, "APPEND_ONLY_VIOLATION"):
            self.conn.execute("UPDATE observations SET ml = 0")

    def test_row_survives_delete_attempt(self):
        rid = "11111111-0000-0000-0000-000000000003"
        confirm(self.conn, 200, "Log 200 ml water", rid)
        try:
            self.conn.execute("DELETE FROM observations WHERE id = ?", (rid,))
        except Exception:
            pass
        self.conn.rollback()
        count = self.conn.execute("SELECT COUNT(*) FROM observations").fetchone()[0]
        self.assertEqual(count, 1)

    def test_append_still_works(self):
        confirm(self.conn, 150, "Log 150 ml water", "11111111-0000-0000-0000-000000000004")
        confirm(self.conn, 250, "Log 250 ml water", "11111111-0000-0000-0000-000000000005")
        count = self.conn.execute("SELECT COUNT(*) FROM observations").fetchone()[0]
        self.assertEqual(count, 2)


if __name__ == "__main__":
    unittest.main()
