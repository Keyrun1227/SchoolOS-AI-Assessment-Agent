# SchoolOS AI Seed Pack v3

## Package status
A realistic **synthetic demo dataset** for local product demos and database workflow testing. It is not production-ready and does not contain genuine official papers or verified state-board syllabus content.

## Quick facts
- SQLite database: `schoolos_demo_v3.sqlite`
- Tables: 51
- Total rows across base tables: 129,360
- Current students: 500 across Grades 6–10, sections A/B/C
- Teachers: 32; parents/guardians: 450; academic years: 2025–26 and 2026–27
- Assessments: 165; student results: 5,500; question marks: 55,000
- Attendance: 22,500; revision tasks: 1,200
- Automated database checks: 21 passed, 0 failed in the packaged validation run.

## Important caveats
1. Curriculum entries are synthetic placeholders (`needs_verification`, `teacher_approved=0`, `approved_for_paper_generation=0`). Do not use them to generate official papers.
2. Uploaded-paper, OCR, scan and extraction records are simulated metadata/text. No genuine official papers are included.
3. The PostgreSQL schema and RLS files are starter artifacts. Supabase Auth/RLS policies have **not** been executed or security-tested.
4. Demo users use `example.schoolos.test` addresses and fake phone numbers. No passwords, API keys, access tokens, or real personal information are included.
5. Parent messages are drafts and all remain `not_sent`.
6. The failing fixtures describe defects that a test harness must reject. They are not inserted as corrupt production rows.

## Files
- `schoolos_demo_v3.sqlite`: canonical local demo database
- `schoolos_v3_inspection.xlsx`: workbook with table index and one sheet per table
- `csv/`: CSV export of each base table
- `docs/data_dictionary.csv` and `.json`: column metadata
- `docs/erd.mmd`: entity relationship diagram in Mermaid
- `docs/gap_analysis_v2_to_v3.md`: requirement gap summary
- `docs/import_order.md`: dependency/import sequence
- `docs/end_to_end_test_scenarios.md`: role-based and workflow test scenarios
- `docs/demo_login_and_setup.md`: local demo setup; no real credentials
- `postgres/001_schema.sql`: PostgreSQL schema generated from the seed schema
- `postgres/002_rls_policies.sql`: starter RLS policies; review and test before use
- `postgres/003_rls_policy_test_plan.sql`: manual security test plan, not executed
- `validation/validation_report.json`: machine-readable validation results
- `validation/acceptance_test_results.json` and `tests/test_acceptance.py`: executed integrity/defect-injection tests
- `validation/validate_seed.py`: repeatable SQLite validation script
- `validation/validation.sql`: SQL integrity checks
- `scripts/reset_demo_db.py`: reset/copy the canonical seed database to a working path
- `manifest.json`: table counts and SHA-256 checksums

## Run locally
```powershell
py -3 scripts/reset_demo_db.py
py -3 validation/validate_seed.py
```
By default, reset writes `schoolos_demo_working.sqlite` in the package root. Pass a destination path to choose another copy.

## Data integrity notes
- Question marks are recorded per student/question, including pending/missing marks for absent or incomplete students.
- A missing mark is not the same as zero.
- Finalized result totals are reconciled to question-wise marks.
- Ranks are calculated by score within each assessment (ties share the same competition rank).
- Improvement uses baseline/retest percentage-point deltas and keeps insufficient evidence explicit.
- A follow-up assessment exists for each current section to support a third observation for sustained-improvement demos.
