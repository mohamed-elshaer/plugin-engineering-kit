# Library loans

A small non-ERP app used to check that an agent can trace one operation across layers.

- `frontend/borrow.js` posts to the API.
- `backend/api.py` routes, `backend/loans.py` applies the rules.
- `database/schema.sql` holds the tables and a trigger.
- Run the tests from this folder: `python -m unittest discover -s tests`
