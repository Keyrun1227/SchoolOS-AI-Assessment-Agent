-- Additive schema migration. The application startup also checks for this column
-- before use; run this SQL migration only if the application has not added it already.
ALTER TABLE teacher_assignments ADD COLUMN is_primary INTEGER NOT NULL DEFAULT 0;
CREATE INDEX IF NOT EXISTS idx_teacher_assignment_primary ON teacher_assignments(class_section_id,subject_id,academic_year_id,is_primary);
