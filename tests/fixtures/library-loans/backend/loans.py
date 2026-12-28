"""Loan rules."""

MAX_ACTIVE_LOANS = 3


class LoanError(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def borrow(db, member_id: int, book_id: int) -> int:
    with db:  # one transaction: both writes commit or neither does
        member = db.execute("SELECT suspended FROM members WHERE id = ?", (member_id,)).fetchone()
        if member is None or member[0]:
            raise LoanError("MEMBER_NOT_ALLOWED")
        active = db.execute(
            "SELECT COUNT(*) FROM loans WHERE member_id = ? AND returned_at IS NULL", (member_id,)
        ).fetchone()[0]
        if active >= MAX_ACTIVE_LOANS:
            raise LoanError("LOAN_LIMIT")
        taken = db.execute("UPDATE books SET available = 0 WHERE id = ? AND available = 1", (book_id,))
        if taken.rowcount != 1:
            raise LoanError("BOOK_UNAVAILABLE")
        loan = db.execute("INSERT INTO loans (member_id, book_id) VALUES (?, ?)", (member_id, book_id))
        return loan.lastrowid


def borrow_without_checks(db, member_id: int, book_id: int) -> None:
    """Old import helper. Nothing calls it."""
    db.execute("INSERT INTO loans (member_id, book_id) VALUES (?, ?)", (member_id, book_id))
