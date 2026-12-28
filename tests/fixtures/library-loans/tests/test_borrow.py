import sqlite3
import unittest
from pathlib import Path

from backend.api import post_loans

SCHEMA = Path(__file__).resolve().parents[1] / "database" / "schema.sql"


class BorrowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript(SCHEMA.read_text(encoding="utf-8"))
        with self.db:
            self.db.execute("INSERT INTO members (id, name) VALUES (1, 'Sara')")
            self.db.executemany("INSERT INTO books (id, title) VALUES (?, 't')", [(i,) for i in range(1, 6)])

    def borrow(self, book_id: int) -> tuple[int, dict]:
        return post_loans(self.db, {"member_id": 1}, {"book_id": book_id})

    def test_borrow_marks_book_and_audits(self) -> None:
        self.assertEqual(self.borrow(1)[0], 201)
        self.assertEqual(self.db.execute("SELECT available FROM books WHERE id = 1").fetchone()[0], 0)
        self.assertEqual(self.db.execute("SELECT action FROM loan_audit").fetchall(), [("borrowed",)])

    def test_fourth_active_loan_is_refused(self) -> None:
        for book_id in (1, 2, 3):
            self.assertEqual(self.borrow(book_id)[0], 201)
        self.assertEqual(self.borrow(4), (409, {"error": "LOAN_LIMIT"}))


if __name__ == "__main__":
    unittest.main()
