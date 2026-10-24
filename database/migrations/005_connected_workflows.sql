-- SchoolOS connected workflows v0.5. Safe to apply repeatedly.
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS school_updates (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  school_id INTEGER NOT NULL REFERENCES schools(id),
  student_id INTEGER REFERENCES students(id),
  parent_id INTEGER REFERENCES parents(id),
  author_teacher_id INTEGER REFERENCES teachers(id),
  title TEXT NOT NULL,
  body TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'draft' CHECK(status IN ('draft','approved','archived')),
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  approved_at TEXT,
  approved_by_user_id INTEGER REFERENCES users(id)
);
CREATE INDEX IF NOT EXISTS idx_school_updates_parent ON school_updates(school_id,parent_id,status,created_at);
CREATE INDEX IF NOT EXISTS idx_school_updates_student ON school_updates(school_id,student_id,status,created_at);
CREATE TABLE IF NOT EXISTS parent_meeting_requests (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  school_id INTEGER NOT NULL REFERENCES schools(id),
  parent_id INTEGER NOT NULL REFERENCES parents(id),
  student_id INTEGER NOT NULL REFERENCES students(id),
  requested_by_user_id INTEGER NOT NULL REFERENCES users(id),
  preferred_date TEXT,
  message TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'requested' CHECK(status IN ('requested','scheduled','completed','cancelled')),
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  FOREIGN KEY(parent_id, student_id) REFERENCES parent_student_links(parent_id, student_id)
);
CREATE INDEX IF NOT EXISTS idx_meeting_requests_parent ON parent_meeting_requests(parent_id,status,created_at);
CREATE TABLE IF NOT EXISTS workflow_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  school_id INTEGER NOT NULL REFERENCES schools(id),
  actor_role TEXT NOT NULL,
  actor_entity_id INTEGER,
  event_type TEXT NOT NULL,
  entity_type TEXT NOT NULL,
  entity_id INTEGER NOT NULL,
  details_json TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_workflow_events_entity ON workflow_events(school_id,entity_type,entity_id,created_at);
