CREATE TABLE members (id INTEGER PRIMARY KEY, name TEXT NOT NULL, suspended INTEGER NOT NULL DEFAULT 0);
CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT NOT NULL, available INTEGER NOT NULL DEFAULT 1);
CREATE TABLE loans (
  id INTEGER PRIMARY KEY,
  member_id INTEGER NOT NULL REFERENCES members(id),
  book_id INTEGER NOT NULL REFERENCES books(id),
  returned_at TEXT
);
CREATE TABLE loan_audit (loan_id INTEGER NOT NULL, action TEXT NOT NULL);

CREATE TRIGGER loans_audit_insert AFTER INSERT ON loans
BEGIN
  INSERT INTO loan_audit (loan_id, action) VALUES (NEW.id, 'borrowed');
END;
