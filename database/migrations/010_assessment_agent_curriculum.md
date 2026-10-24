# Migration 010 — Assessment Agent and Curriculum Provenance

The migration is implemented as an idempotent additive migration in `backend/app/main.py::_ensure_app_tables`, called through `app_db()`.

It adds:
- `assessment_questions.options_json` for multiple-choice answer options.
- Curriculum source metadata: academic year, medium, verification status, source hash, verification timestamp, notes, and optional school scope for custom teacher topics.
- `curriculum_import_audit` and `assessment_agent_events` audit tables.
- Official Telangana/AP source registry rows marked `source_available`, not approved curriculum.
- School-scoped `teacher_custom_scope` topics, explicitly unverified and excluded from AI curriculum grounding.

It does not promote synthetic demo rows to verified. Existing assessment and question IDs are preserved. Back up the SQLite database before deploying any schema migration.
