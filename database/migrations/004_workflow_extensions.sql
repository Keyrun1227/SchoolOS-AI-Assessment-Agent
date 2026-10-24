-- v0.4 workflow additions. Safe to apply repeatedly.
CREATE TABLE IF NOT EXISTS student_revision_goals (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id INTEGER NOT NULL REFERENCES students(id),
  topic_text TEXT NOT NULL,
  due_date TEXT,
  is_done INTEGER NOT NULL DEFAULT 0 CHECK (is_done IN (0,1)),
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  completed_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_student_revision_goals_student ON student_revision_goals(student_id, is_done, created_at);
