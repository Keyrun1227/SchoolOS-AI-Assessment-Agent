-- Add an append-only audit trail for question-level mark entry and corrections.
CREATE TABLE IF NOT EXISTS question_mark_audit (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  school_id INTEGER NOT NULL,
  assessment_id INTEGER NOT NULL,
  assessment_result_id INTEGER NOT NULL,
  question_id INTEGER NOT NULL,
  old_marks REAL,
  new_marks REAL,
  actor_role TEXT NOT NULL,
  actor_entity_id INTEGER NOT NULL,
  change_reason TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_question_mark_audit_result
  ON question_mark_audit(assessment_result_id, question_id, created_at);
