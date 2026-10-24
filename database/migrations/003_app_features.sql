-- SchoolOS dynamic UI support tables. Safe to apply repeatedly in SQLite.
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS school_todos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  school_id INTEGER NOT NULL REFERENCES schools(id),
  title TEXT NOT NULL,
  owner TEXT NOT NULL DEFAULT 'Myself',
  due_date TEXT,
  is_done INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS principal_notes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  school_id INTEGER NOT NULL REFERENCES schools(id),
  note_text TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE(school_id)
);
CREATE TABLE IF NOT EXISTS teacher_daily_plans (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  teacher_id INTEGER NOT NULL REFERENCES teachers(id),
  plan_date TEXT NOT NULL,
  plan_text TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE(teacher_id, plan_date)
);
CREATE TABLE IF NOT EXISTS generated_papers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  school_id INTEGER NOT NULL REFERENCES schools(id),
  teacher_id INTEGER REFERENCES teachers(id),
  class_section_id INTEGER REFERENCES class_sections(id),
  subject_id INTEGER REFERENCES subjects(id),
  title TEXT NOT NULL,
  scope_text TEXT NOT NULL,
  duration_minutes INTEGER NOT NULL,
  max_marks REAL NOT NULL,
  constraints_json TEXT NOT NULL,
  paper_json TEXT NOT NULL,
  provider TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'draft',
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
