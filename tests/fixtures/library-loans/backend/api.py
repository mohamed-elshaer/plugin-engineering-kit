"""POST /loans handler, independent of any web framework."""

from backend.loans import LoanError, borrow

STATUS = {"MEMBER_NOT_ALLOWED": 403, "LOAN_LIMIT": 409, "BOOK_UNAVAILABLE": 409}


def post_loans(db, session: dict, body: dict) -> tuple[int, dict]:
    if "member_id" not in session:
        return 401, {"error": "UNAUTHENTICATED"}
    try:
        # The member comes from the session, never from the request body.
        loan_id = borrow(db, session["member_id"], int(body["book_id"]))
    except LoanError as error:
        return STATUS[error.code], {"error": error.code}
    return 201, {"loan_id": loan_id}
