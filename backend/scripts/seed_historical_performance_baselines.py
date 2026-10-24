"""Idempotently add synthetic prior-year assessment results for comparison dashboards.

The seed preserves all existing rows. It creates a historical comparison copy for each
published assessment in the current academic year, using completed enrollments from the
same grade/section in the prior academic year. Scores are derived deterministically from
current results, with a modest improvement trend in grades 6-9 and a modest decline in
grade 10 so the dashboard can exercise both positive and negative comparisons.

This is demo-only synthetic history, not real student history.
"""
from __future__ import annotations
import os, sqlite3, sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve()
DEFAULT_DB = HERE.parents[2] / "database" / "schoolos_demo_v3.sqlite"
DB_PATH = Path(os.environ.get("SCHOOL_OS_DB_PATH", str(DEFAULT_DB))).expanduser().resolve()
MARKER = "schoolos:historical-performance-baseline:v1:source="


def main() -> int:
    if not DB_PATH.exists():
        print(f"Database not found: {DB_PATH}", file=sys.stderr)
        return 2
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    try:
        con.execute("BEGIN IMMEDIATE")
        current = con.execute("SELECT id,start_date,end_date FROM academic_years WHERE is_current=1 ORDER BY id DESC LIMIT 1").fetchone()
        previous = con.execute("SELECT id,start_date,end_date FROM academic_years WHERE is_current=0 ORDER BY start_date DESC LIMIT 1").fetchone()
        if not current or not previous:
            raise RuntimeError("Current and previous academic years are required to seed comparison data.")
        cur_start, cur_end = date.fromisoformat(current['start_date']), min(date.fromisoformat(current['end_date']), date.today())
        prev_start, prev_end = date.fromisoformat(previous['start_date']), date.fromisoformat(previous['end_date'])
        if cur_end <= cur_start or prev_end <= prev_start:
            raise RuntimeError("Academic-year date ranges are invalid.")
        # Comparison endpoint's prior window is immediately before current-year start.
        compare_end = cur_start - timedelta(days=1)
        current_days = max((cur_end-cur_start).days, 1)
        prior_window_start = compare_end - timedelta(days=current_days)

        # The source seed has no prior-year Grade 10 enrollments because that cohort
        # graduated. Add a small, clearly synthetic alumni cohort so the Grade 10
        # historical comparison is backed by actual enrollment/result relationships.
        school_id = int(con.execute("SELECT id FROM schools ORDER BY id LIMIT 1").fetchone()[0])
        grade10_sections = con.execute("""
          SELECT cs.id,cs.section_name FROM class_sections cs JOIN grades g ON g.id=cs.grade_id
          WHERE cs.school_id=? AND cs.academic_year_id=? AND g.grade_number=10 ORDER BY cs.section_name
        """, (school_id, previous['id'])).fetchall()
        created_alumni = 0
        for section in grade10_sections:
            existing_count = con.execute("SELECT COUNT(*) FROM enrollments WHERE class_section_id=? AND academic_year_id=? AND enrollment_status='completed'", (section['id'], previous['id'])).fetchone()[0]
            target_count = 32 if section['section_name'] != 'B' else 33
            for idx in range(int(existing_count)+1, target_count+1):
                code = f"HIST10-{section['section_name']}-{idx:03d}"
                student = con.execute("SELECT id FROM students WHERE student_code=?", (code,)).fetchone()
                if student:
                    student_id = int(student['id'])
                else:
                    first_names = ('Aarav','Ananya','Ishaan','Meera','Rohan','Sana','Kabir','Diya','Aditya','Nitya','Arjun','Priya')
                    last_names = ('Reddy','Sharma','Kumar','Patel','Rao','Das','Khan','Varma','Naidu','Gupta','Mishra','Devi')
                    first = first_names[(idx + ord(section['section_name'])) % len(first_names)]
                    last = last_names[(idx*3 + ord(section['section_name'])) % len(last_names)]
                    cur_student = con.execute("""
                      INSERT INTO students(school_id,student_code,first_name,last_name,date_of_birth,gender,admission_date,status)
                      VALUES(?,?,?,?,?,?,?,?)
                    """, (school_id, code, first, last, f"2009-{(idx%12)+1:02d}-{(idx%27)+1:02d}", 'unspecified', previous['start_date'], 'alumni'))
                    student_id = int(cur_student.lastrowid)
                existing_enrollment = con.execute("SELECT id FROM enrollments WHERE student_id=? AND academic_year_id=?", (student_id, previous['id'])).fetchone()
                if not existing_enrollment:
                    con.execute("""
                      INSERT INTO enrollments(student_id,class_section_id,academic_year_id,roll_number,enrollment_status,start_date,end_date)
                      VALUES(?,?,?,?,?,?,?)
                    """, (student_id, section['id'], previous['id'], idx, 'completed', previous['start_date'], previous['end_date']))
                    created_alumni += 1

        current_assessments = con.execute("""
          SELECT a.*, g.grade_number, cs.section_name
          FROM assessments a
          JOIN class_sections cs ON cs.id=a.class_section_id
          JOIN grades g ON g.id=cs.grade_id
          WHERE a.academic_year_id=? AND a.status='published'
            AND a.scheduled_date BETWEEN ? AND ?
          ORDER BY a.scheduled_date,a.id
        """, (current['id'], cur_start.isoformat(), cur_end.isoformat())).fetchall()

        inserted_assessments = inserted_results = skipped = 0
        for a in current_assessments:
            source_id = int(a['id'])
            marker = f"{MARKER}{source_id}"
            existing = con.execute("SELECT id FROM assessments WHERE source_path=?", (marker,)).fetchone()
            if existing:
                skipped += 1
                continue
            prior_section = con.execute("""
              SELECT id FROM class_sections
              WHERE academic_year_id=? AND grade_id=(SELECT grade_id FROM class_sections WHERE id=?)
                AND section_name=? AND school_id=?
              LIMIT 1
            """, (previous['id'], a['class_section_id'], a['section_name'], a['school_id'])).fetchone()
            if not prior_section:
                continue
            # Map dates proportionally into the prior academic year, while keeping all
            # generated records inside both the prior year and comparison window.
            source_day = date.fromisoformat(a['scheduled_date'])
            ratio = max(0.0, min(1.0, (source_day-cur_start).days/current_days))
            target_span = max((prev_end-prev_start).days, 1)
            target_day = prev_start + timedelta(days=round(ratio*target_span))
            target_day = min(target_day, prev_end, compare_end)
            target_day = max(target_day, prior_window_start, prev_start)
            title = f"Historical comparison · {a['title']}"
            cur = con.execute("""
              INSERT INTO assessments
                (school_id,academic_year_id,class_section_id,subject_id,teacher_id,title,
                 assessment_type,coverage_type,difficulty,duration_minutes,max_marks,status,
                 scheduled_date,published_at,source_path,is_synthetic,baseline_assessment_id)
              VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, (a['school_id'], previous['id'], prior_section['id'], a['subject_id'], a['teacher_id'], title,
                  a['assessment_type'], a['coverage_type'], a['difficulty'], a['duration_minutes'], a['max_marks'],
                  'published', target_day.isoformat(), target_day.isoformat(), marker, 1, None))
            prior_assessment_id = int(cur.lastrowid)
            inserted_assessments += 1

            current_results = con.execute("""
              SELECT ar.percentage, ar.total_marks, ar.max_marks, e.roll_number
              FROM assessment_results ar
              JOIN enrollments e ON e.id=ar.enrollment_id
              WHERE ar.assessment_id=? AND ar.finalized=1 AND ar.result_status='finalized'
              ORDER BY e.roll_number, ar.student_id
            """, (source_id,)).fetchall()
            prior_roster = con.execute("""
              SELECT e.id enrollment_id,e.student_id,e.roll_number
              FROM enrollments e
              WHERE e.class_section_id=? AND e.academic_year_id=? AND e.enrollment_status='completed'
              ORDER BY e.roll_number,e.student_id
            """, (prior_section['id'], previous['id'])).fetchall()
            if not current_results or not prior_roster:
                continue
            # Align by relative roster position so different historical/current cohort
            # sizes remain deterministic and no current student is reassigned to the past.
            grade = int(a['grade_number'])
            delta = 4.0 if grade in (6, 7, 8, 9) else -2.0
            for i, enrollment in enumerate(prior_roster):
                if len(prior_roster) == 1 or len(current_results) == 1:
                    src_index = 0
                else:
                    src_index = round(i*(len(current_results)-1)/(len(prior_roster)-1))
                src = current_results[src_index]
                base_pct = float(src['percentage'] if src['percentage'] is not None else 0.0)
                # Previous grades 6-9 are lower than current results; grade 10 is slightly
                # higher, producing a realistic mix rather than hardcoding the KPI count.
                pct = max(0.0, min(100.0, base_pct-delta))
                max_marks = float(a['max_marks'] or src['max_marks'] or 100.0)
                total_marks = round(max_marks*pct/100.0, 2)
                con.execute("""
                  INSERT OR IGNORE INTO assessment_results
                    (assessment_id,student_id,enrollment_id,result_status,total_marks,max_marks,
                     percentage,rank_in_section,submitted_at,finalized)
                  VALUES (?,?,?,?,?,?,?,?,?,1)
                """, (prior_assessment_id, enrollment['student_id'], enrollment['enrollment_id'],
                      'finalized', total_marks, max_marks, round(pct,2), None, target_day.isoformat()))
                inserted_results += con.execute("SELECT changes()").fetchone()[0]
        con.commit()
        # Summarize the actual comparison outcome from persisted data.
        report = con.execute("""
          SELECT g.grade_number,
            ROUND(AVG(CASE WHEN a.academic_year_id=? THEN ar.percentage END),1) current_avg,
            ROUND(AVG(CASE WHEN a.academic_year_id=? THEN ar.percentage END),1) previous_avg
          FROM assessments a JOIN class_sections cs ON cs.id=a.class_section_id
          JOIN grades g ON g.id=cs.grade_id JOIN assessment_results ar ON ar.assessment_id=a.id
          WHERE a.school_id=(SELECT id FROM schools ORDER BY id LIMIT 1)
            AND a.status='published' AND ar.finalized=1 AND ar.result_status='finalized'
            AND ((a.academic_year_id=? AND a.scheduled_date BETWEEN ? AND ?)
              OR (a.academic_year_id=? AND a.scheduled_date BETWEEN ? AND ?))
            AND g.grade_number BETWEEN 6 AND 10
          GROUP BY g.grade_number ORDER BY g.grade_number
        """, (current['id'], previous['id'], current['id'], cur_start.isoformat(), cur_end.isoformat(),
              previous['id'], prior_window_start.isoformat(), compare_end.isoformat())).fetchall()
        print(f"Database: {DB_PATH}")
        print(f"Added historical Grade 10 alumni enrollments: {created_alumni}")
        print(f"Inserted historical assessments: {inserted_assessments}; results: {inserted_results}; already existed: {skipped}")
        print("Persisted grade comparison (current vs prior):")
        for r in report:
            change = None if r['current_avg'] is None or r['previous_avg'] is None else round(r['current_avg']-r['previous_avg'],1)
            print(f"  Class {r['grade_number']}: current={r['current_avg']}%, previous={r['previous_avg']}%, change={change} pts")
        return 0
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

if __name__ == '__main__':
    raise SystemExit(main())
