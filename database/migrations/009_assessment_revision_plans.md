# Migration 009 — Assessment rubrics and revision plans

**Applied by:** the idempotent schema initializer in `backend/app/main.py` when the backend opens the configured database. `backend/scripts/migrate_v010.py` invokes the same initializer. Existing v0.9/v0.10 SQLite databases are supported.

## Additive changes

- Adds `assessment_questions.marking_rubric TEXT NOT NULL DEFAULT 'Teacher review required: add marking criteria.'` only when the column is missing. Existing question text, answer keys, marks and IDs are unchanged.
- Creates `assessment_revision_plans` if absent, storing the school, assessment, teacher, optional target student, selected topic IDs, editable JSON plan, provider label, draft/approved status and approval timestamp.
- Adds an index for school/assessment/status lookup.

## Safety and rollback

The schema changes are additive and repeatable; no existing rows are deleted or rewritten. The rubric default explicitly signals that a teacher must supply criteria. Back up the database before deployment. To roll back application code, retain the added column/table; older application versions ignore unknown columns/tables. Do not drop the table if revision plans have already been approved/assigned.
