-- Append-only question edit history. This migration is additive and safe to rerun.
CREATE TABLE IF NOT EXISTS assessment_question_revisions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  school_id INTEGER NOT NULL REFERENCES schools(id),
  assessment_id INTEGER NOT NULL REFERENCES assessments(id),
  question_id INTEGER NOT NULL REFERENCES assessment_questions(id),
  version_number INTEGER NOT NULL,
  before_json TEXT NOT NULL,
  after_json TEXT NOT NULL,
  actor_role TEXT NOT NULL,
  actor_entity_id INTEGER NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_question_revisions_assessment ON assessment_question_revisions(assessment_id,version_number,question_id);
