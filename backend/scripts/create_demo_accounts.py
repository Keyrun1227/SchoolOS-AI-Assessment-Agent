"""Create four LOCAL-ONLY SchoolOS demo accounts in a disposable SQLite copy.

Usage: SCHOOL_OS_DB_PATH=... python scripts/create_demo_accounts.py
Passwords are intentionally documented for local synthetic-data testing only.
Never run this against a production database.
"""
import hashlib
import os
import secrets
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = Path(os.getenv("SCHOOL_OS_DB_PATH", str(ROOT / "database" / "schoolos_manual_test.sqlite")))
DEMO_ACCOUNTS = [
    {"email": "principal.demo@schoolos.test", "password": "Principal-Demo-2026!", "role": "principal", "entity_id": None},
    {"email": "teacher.demo@schoolos.test", "password": "Teacher-Demo-2026!", "role": "teacher", "entity_table": "teachers", "entity_key": "employee_code", "entity_value": "DEMO-SRAVANI-001", "fallback_sql": "SELECT id,school_id FROM teachers WHERE school_id=? ORDER BY id LIMIT 1"},
    {"email": "student.demo@schoolos.test", "password": "Student-Demo-2026!", "role": "student", "entity_table": "students", "entity_key": "student_code", "entity_value": "ST-0801", "fallback_sql": "SELECT id,school_id FROM students WHERE school_id=? ORDER BY id LIMIT 1"},
    {"email": "parent.demo@schoolos.test", "password": "Parent-Demo-2026!", "role": "parent", "entity_table": "parents", "entity_key": "parent_code", "entity_value": "DEMO-PARENT-001", "fallback_sql": "SELECT id,school_id FROM parents WHERE school_id=? ORDER BY id LIMIT 1"},
]

def password_hash(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1).hex()
    return f"scrypt${salt.hex()}${digest}"

def main():
    if not DB_PATH.exists():
        raise SystemExit(f"Database not found: {DB_PATH}\nCopy database/schoolos_demo_v3.sqlite to database/schoolos_manual_test.sqlite first.")
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        con.execute("PRAGMA foreign_keys=ON")
        con.executescript("""
        CREATE TABLE IF NOT EXISTS auth_accounts (
          id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT NOT NULL UNIQUE,
          password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('school_admin','principal','teacher','student','parent')),
          school_id INTEGER NOT NULL REFERENCES schools(id), entity_id INTEGER,
          active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS auth_sessions (
          jti TEXT PRIMARY KEY, account_id INTEGER NOT NULL REFERENCES auth_accounts(id),
          expires_at INTEGER NOT NULL, revoked INTEGER NOT NULL DEFAULT 0,
          created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
        CREATE INDEX IF NOT EXISTS idx_auth_sessions_account ON auth_sessions(account_id);
        """)
        school = con.execute("SELECT id FROM schools ORDER BY id LIMIT 1").fetchone()
        if not school:
            raise SystemExit("No school record found in database.")
        school_id = school["id"]
        for acct in DEMO_ACCOUNTS:
            entity_id = acct.get("entity_id")
            if acct.get("entity_table"):
                table = acct["entity_table"]
                key = acct["entity_key"]
                # Table/key names are fixed by the local-only script configuration above.
                row = con.execute(f"SELECT id,school_id FROM {table} WHERE school_id=? AND {key}=? ORDER BY id DESC LIMIT 1", (school_id, acct["entity_value"])).fetchone()
                if not row:
                    row = con.execute(acct["fallback_sql"], (school_id,)).fetchone()
                if not row or row["school_id"] != school_id:
                    raise SystemExit(f"No valid demo entity found for role {acct['role']} in school {school_id}.")
                entity_id = int(row["id"])
            existing = con.execute("SELECT id FROM auth_accounts WHERE lower(email)=lower(?)", (acct["email"],)).fetchone()
            values = (password_hash(acct["password"]), acct["role"], school_id, entity_id, acct["email"])
            if existing:
                con.execute("UPDATE auth_accounts SET password_hash=?,role=?,school_id=?,entity_id=?,active=1 WHERE email=?", values)
            else:
                con.execute("INSERT INTO auth_accounts(password_hash,role,school_id,entity_id,email) VALUES(?,?,?,?,?)", values)
        con.commit()
        print(f"Demo accounts ready in: {DB_PATH}")
        print("LOCAL TEST ONLY — synthetic data; do not use in production.")
        for acct in DEMO_ACCOUNTS:
            print(f"{acct['role']}: {acct['email']} / {acct['password']}")
    finally:
        con.close()

if __name__ == "__main__":
    main()
