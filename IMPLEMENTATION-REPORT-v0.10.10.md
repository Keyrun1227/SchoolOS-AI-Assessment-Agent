# SchoolOS AI v0.10.10 — Demo-readiness update

## Implemented in this checkpoint
- Targeted retest paper conversion now reads `target_topic_ids` as the new assessment scope, so each generated retest question can be auto-mapped against the selected weak-topic curriculum IDs. Suggested mappings remain visibly pending teacher review; the app does not silently approve mappings.
- Timetable API no longer needs to return all weekdays when the selected day has no entries. Older demo databases with Monday–Friday entries use the Friday period pattern as a Saturday fallback only when no Saturday schedule exists. The timetable page labels the actual local day and only shows that day's entries.
- Demo seed schedule now covers Monday through Saturday, and packaged SQLite data includes Saturday schedule entries.
- Teacher Revision & retests groups task records by assessment/class, summarizes student/topic/progress counts, and puts student-level topic details behind expandable sections.
- Student Home summarizes revision work by plan instead of listing every topic task separately; My revision groups tasks by assessment with topic-level checkboxes inside the group.

## Verification actually run
- `python -m pytest -q backend`: **51 passed**, including a regression assertion that retest question mappings are created automatically and remain pending teacher review.
- Timetable regression test simulates an older Monday–Friday database and verifies Saturday returns only Saturday-labelled periods, not the whole week.
- `python -m py_compile backend/app/main.py backend/tests/test_api.py backend/scripts/seed_connected_demo_workflows.py`: passed.
- `node --check frontend/public/schoolos-api-bridge.js`: passed.
- `npm install --no-audit --no-fund`: **timed out** in this environment. A Next.js production build and browser end-to-end acceptance are **not verified** in this checkpoint.
- This is still a demo build using fictional data. Before public hosting with customers, configure production authentication/secrets, HTTPS, database backups, school isolation/security review, AI provider keys as needed, and complete full browser acceptance testing.
