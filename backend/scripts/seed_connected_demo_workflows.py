from __future__ import annotations
import datetime as dt, hashlib, os, secrets, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = Path(os.getenv("SCHOOL_OS_DB_PATH", str(ROOT / "database" / "schoolos_demo_v3.sqlite")))

def pw_hash(password: str) -> str:
    salt = secrets.token_bytes(16)
    return f"scrypt${salt.hex()}${hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1).hex()}"

def main():
    if not DB.exists():
        raise SystemExit(f"Database not found: {DB}")
    con = sqlite3.connect(DB, timeout=30)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    con.execute("PRAGMA busy_timeout=30000")
    assignment_columns={r[1] for r in con.execute("PRAGMA table_info(teacher_assignments)").fetchall()}
    if "is_primary" not in assignment_columns:
        con.execute("ALTER TABLE teacher_assignments ADD COLUMN is_primary INTEGER NOT NULL DEFAULT 0")
    try:
        con.execute("BEGIN IMMEDIATE")
        con.executescript(Path(__file__).resolve().parents[2].joinpath("database/migrations/005_connected_workflows.sql").read_text(encoding="utf-8"))
        school_id = con.execute("SELECT id FROM schools WHERE is_demo=1 ORDER BY id LIMIT 1").fetchone()["id"]
        year_id = con.execute("SELECT id FROM academic_years WHERE school_id=? AND is_current=1 LIMIT 1", (school_id,)).fetchone()["id"]
        def one(sql, args=()):
            r=con.execute(sql,args).fetchone()
            return dict(r) if r else None
        def user(email, name):
            r=one("SELECT id FROM users WHERE lower(email)=lower(?)",(email,))
            if r:
                con.execute("UPDATE users SET display_name=?,account_status='active',is_synthetic=1 WHERE id=?",(name,r["id"]))
                uid=r["id"]
            else:
                cur=con.execute("INSERT INTO users(email,display_name,account_status,is_synthetic) VALUES(?,?,'active',1)",(email,name)); uid=cur.lastrowid
            con.execute("INSERT OR IGNORE INTO school_memberships(school_id,user_id,membership_status) VALUES(?,?,'active')",(school_id,uid))
            return uid
        def account(email,password,role,entity_id):
            r=one("SELECT id FROM auth_accounts WHERE lower(email)=lower(?)",(email,))
            h=pw_hash(password)
            if r:
                con.execute("UPDATE auth_accounts SET password_hash=?,role=?,school_id=?,entity_id=?,active=1 WHERE id=?",(h,role,school_id,entity_id,r["id"]))
            else:
                con.execute("INSERT INTO auth_accounts(email,password_hash,role,school_id,entity_id,active) VALUES(?,?,?,?,?,1)",(email,h,role,school_id,entity_id))
        # A dedicated, clearly synthetic teacher entity avoids repointing a real/demo teacher's existing records.
        teacher_user=user("teacher.demo@schoolos.test","Sravani Rao")
        teacher=one("SELECT id FROM teachers WHERE school_id=? AND employee_code='DEMO-SRAVANI-001'",(school_id,))
        if teacher:
            teacher_id=teacher["id"]
            con.execute("UPDATE teachers SET user_id=?,first_name='Sravani',last_name='Rao',email='teacher.demo@schoolos.test',status='active' WHERE id=?",(teacher_user,teacher_id))
        else:
            teacher_id=con.execute("INSERT INTO teachers(school_id,user_id,employee_code,first_name,last_name,email,hire_date,status) VALUES(?,?,?,?,?,?,date('now'),'active')",(school_id,teacher_user,'DEMO-SRAVANI-001','Sravani','Rao','teacher.demo@schoolos.test')).lastrowid
        account("teacher.demo@schoolos.test","Teacher-Demo-2026!","teacher",teacher_id)
        class_ids={}
        for grade,section in [(8,'A'),(9,'A'),(10,'B'),(5,'B')]:
            row=one("SELECT cs.id FROM class_sections cs JOIN grades g ON g.id=cs.grade_id WHERE cs.school_id=? AND cs.academic_year_id=? AND g.grade_number=? AND cs.section_name=?",(school_id,year_id,grade,section))
            if not row:
                grade_row=one("SELECT id FROM grades WHERE grade_number=?",(grade,))
                if not grade_row:
                    raise RuntimeError(f"Missing grade {grade}")
                class_id=con.execute("INSERT INTO class_sections(school_id,academic_year_id,grade_id,section_name,class_teacher_id) VALUES(?,?,?,?,?)",(school_id,year_id,grade_row["id"],section,teacher_id if grade == 5 else teacher_id)).lastrowid
                row={"id":class_id}
            class_ids[f"{grade}{section}"]=row["id"]
        science=one("SELECT id FROM subjects WHERE subject_code='SCI'")
        science_id=science["id"] if science else one("SELECT id FROM subjects WHERE lower(name) LIKE '%science%'")["id"]
        for class_name in ("8A","9A","10B"):
            con.execute("INSERT OR IGNORE INTO teacher_assignments(teacher_id,class_section_id,subject_id,academic_year_id,periods_per_week) VALUES(?,?,?,?,4)",(teacher_id,class_ids[class_name],science_id,year_id))
        # Prefer Sravani as the primary Science teacher for the three demo sections,
        # while retaining all existing assignment records for rollback and auditing.
        for class_name in ("8A","9A","10B"):
            con.execute("UPDATE teacher_assignments SET is_primary=0 WHERE class_section_id=? AND subject_id=? AND academic_year_id=?",(class_ids[class_name],science_id,year_id))
            con.execute("UPDATE teacher_assignments SET is_primary=1 WHERE teacher_id=? AND class_section_id=? AND subject_id=? AND academic_year_id=?",(teacher_id,class_ids[class_name],science_id,year_id))
        # The teacher's assigned timetable is explicitly linked to the same assignment/class/subject records.
        # Dedicated timetable slots match the reference schedule without changing other teachers' periods.
        timetable_slots=[
            (101,'09:00','09:40','8A'),
            (102,'10:30','11:10','9A'),
            (103,'12:10','12:50','10B'),
            (104,'13:40','14:20','8A'),
            (105,'14:30','15:10','9A'),
        ]
        # The demo timetable is a recurring weekday schedule, not a Wednesday-only
        # snapshot. Insert missing entries without deleting or rewriting existing ones.
        for weekday in range(1,7):
            for period_number,start_time,end_time,cls in timetable_slots:
                period=one("SELECT id FROM timetable_periods WHERE school_id=? AND start_time=? AND end_time=?",(school_id,start_time,end_time))
                if period:
                    period_id=period["id"]
                else:
                    period_id=con.execute("INSERT INTO timetable_periods(school_id,period_number,start_time,end_time) VALUES(?,?,?,?)",(school_id,period_number,start_time,end_time)).lastrowid
                con.execute("""INSERT INTO timetable_entries(class_section_id,subject_id,teacher_id,period_id,weekday,academic_year_id)
                    SELECT ?,?,?,?,?,? WHERE NOT EXISTS (
                      SELECT 1 FROM timetable_entries WHERE class_section_id=? AND subject_id=? AND teacher_id=?
                        AND period_id=? AND weekday=? AND academic_year_id=?
                    )""",(class_ids[cls],science_id,teacher_id,period_id,weekday,year_id,class_ids[cls],science_id,teacher_id,period_id,weekday,year_id))
        # Dedicated demo student and parent records. Existing generic records remain untouched.
        student_user=user("student.demo@schoolos.test","Aarav Reddy")
        s=one("SELECT id,student_code FROM students WHERE school_id=? AND student_code IN ('ST-0801','DEMO-ST-0801') ORDER BY CASE WHEN student_code='ST-0801' THEN 0 ELSE 1 END LIMIT 1",(school_id,))
        if s:
            student_id=s["id"]
            con.execute("UPDATE students SET student_code='ST-0801',status='demo' WHERE id=?",(student_id,))
        else:
            student_id=con.execute("INSERT INTO students(school_id,student_code,first_name,last_name,date_of_birth,gender,admission_date,status) VALUES(?,?,?,?,?,?,date('now'),'demo')",(school_id,'ST-0801','Aarav','Reddy','2012-05-14','M')).lastrowid
        con.execute("INSERT OR IGNORE INTO student_user_links(user_id,student_id,school_id) VALUES(?,?,?)",(student_user,student_id,school_id))
        account("student.demo@schoolos.test","Student-Demo-2026!","student",student_id)
        enrollment=one("SELECT id FROM enrollments WHERE student_id=? AND class_section_id=? AND academic_year_id=? AND enrollment_status='enrolled'",(student_id,class_ids["8A"],year_id))
        if enrollment:
            enrollment_id=enrollment["id"]
        else:
            enrollment_id=con.execute("INSERT INTO enrollments(student_id,class_section_id,academic_year_id,roll_number,enrollment_status,start_date) VALUES(?,?,?,'ST-0801','enrolled',date('now'))",(student_id,class_ids["8A"],year_id)).lastrowid
        # Dedicated second child for the demo parent.
        anika_user=user("student.anika.demo@schoolos.test","Anika Reddy")
        a=one("SELECT id FROM students WHERE school_id=? AND student_code='DEMO-ST-050B-002'",(school_id,))
        if a:
            anika_id=a["id"]
            con.execute("UPDATE students SET status='demo' WHERE id=?",(anika_id,))
        else: anika_id=con.execute("INSERT INTO students(school_id,student_code,first_name,last_name,date_of_birth,gender,admission_date,status) VALUES(?,?,?,?,?,?,date('now'),'demo')",(school_id,'DEMO-ST-050B-002','Anika','Reddy','2015-02-08','F')).lastrowid
        con.execute("INSERT OR IGNORE INTO student_user_links(user_id,student_id,school_id) VALUES(?,?,?)",(anika_user,anika_id,school_id))
        en=one("SELECT id FROM enrollments WHERE student_id=? AND class_section_id=? AND academic_year_id=? AND enrollment_status='enrolled'",(anika_id,class_ids["5B"],year_id))
        if not en:
            con.execute("INSERT INTO enrollments(student_id,class_section_id,academic_year_id,roll_number,enrollment_status,start_date) VALUES(?,?,?,'ST-0502','enrolled',date('now'))",(anika_id,class_ids["5B"],year_id))
        anika_enrollment=one("SELECT id FROM enrollments WHERE student_id=? AND class_section_id=? AND academic_year_id=? AND enrollment_status='enrolled'",(anika_id,class_ids["5B"],year_id))["id"]
        # Anika's 5B history is intentionally synthetic and labelled as such. Create a
        # small complete cohort so her results, class rank and attendance are calculated
        # by the same database queries as other students, not hardcoded in the UI.
        cohort=[(anika_id,anika_enrollment,"Anika","Reddy",[82,88,91,79])]
        demo_names=[("Ishaan","Demo"),("Meera","Demo"),("Vihaan","Demo"),("Diya","Demo"),("Arjun","Demo"),("Saanvi","Demo"),("Kabir","Demo"),("Aanya","Demo"),("Reyansh","Demo"),("Myra","Demo"),("Advik","Demo"),("Kiara","Demo")]
        for idx,(first,last) in enumerate(demo_names,3):
            code=f"DEMO-ST-050B-{idx:03d}"
            row=one("SELECT id FROM students WHERE school_id=? AND student_code=?",(school_id,code))
            if row: demo_student_id=row["id"]
            else: demo_student_id=con.execute("INSERT INTO students(school_id,student_code,first_name,last_name,date_of_birth,gender,admission_date,status) VALUES(?,?,?,?,?,'U',date('now'),'demo')",(school_id,code,first,last,'2015-01-01')).lastrowid
            enrollment_row=one("SELECT id FROM enrollments WHERE student_id=? AND academic_year_id=?",(demo_student_id,year_id))
            if enrollment_row: demo_enrollment_id=enrollment_row["id"]
            else: demo_enrollment_id=con.execute("INSERT INTO enrollments(student_id,class_section_id,academic_year_id,roll_number,enrollment_status,start_date) VALUES(?,?,?,?,'enrolled',date('now'))",(demo_student_id,class_ids["5B"],year_id,500+idx)).lastrowid
            # Stable per-student synthetic scores, varied by subject, for credible ranks.
            scores=[max(42,min(97,58+((idx*7)%37))),max(40,min(98,62+((idx*11)%34))),max(45,min(99,65+((idx*9)%32))),max(38,min(96,55+((idx*13)%40)))]
            cohort.append((demo_student_id,demo_enrollment_id,first,last,scores))
        grade5_user_id=user("grade5.synthetic.records@schoolos.test","Synthetic Grade 5 Demo Records")
        grade5_teacher=one("SELECT id FROM teachers WHERE school_id=? AND employee_code='DEMO-GRADE5-RECORDS'",(school_id,))
        if grade5_teacher:
            grade5_teacher_id=grade5_teacher["id"]
        else:
            grade5_teacher_id=con.execute("INSERT INTO teachers(school_id,user_id,employee_code,first_name,last_name,email,hire_date,status) VALUES(?,?,?,?,?,?,date('now'),'active')",(school_id,grade5_user_id,'DEMO-GRADE5-RECORDS','Synthetic','Records','grade5.synthetic.records@schoolos.test')).lastrowid
        subject_specs=[("MATH", "Mathematics", "2026-09-04"),("SCI", "Science", "2026-09-11"),("ENG", "English", "2026-09-18"),("SOC", "Social Studies", "2026-09-25")]
        for subject_index,(code,subject_label,exam_date) in enumerate(subject_specs):
            sub=one("SELECT id FROM subjects WHERE subject_code=?",(code,))
            if not sub: continue
            subject_id=sub["id"]
            con.execute("INSERT OR IGNORE INTO teacher_assignments(teacher_id,class_section_id,subject_id,academic_year_id,periods_per_week,is_primary) VALUES(?,?,?,?,2,1)",(grade5_teacher_id,class_ids["5B"],subject_id,year_id))
            assessment=one("SELECT id FROM assessments WHERE school_id=? AND class_section_id=? AND subject_id=? AND academic_year_id=? AND title=?",(school_id,class_ids["5B"],subject_id,year_id,f"Synthetic demo result — Class 5B {subject_label}"))
            if assessment: assessment_id=assessment["id"]
            else:
                assessment_id=con.execute("INSERT INTO assessments(school_id,academic_year_id,class_section_id,subject_id,teacher_id,title,assessment_type,coverage_type,difficulty,duration_minutes,max_marks,status,scheduled_date,published_at,is_synthetic) VALUES(?,?,?,?,?,?,?,?,?,?,100,'published',?, ?,1)",(school_id,year_id,class_ids["5B"],subject_id,grade5_teacher_id,f"Synthetic demo result — Class 5B {subject_label}","demo_assessment","synthetic_demo","moderate",45,exam_date,exam_date)).lastrowid
                version_id=con.execute("INSERT INTO assessment_versions(assessment_id,version_number,change_summary,approved_by_teacher_id,approval_status,created_at) VALUES(?,1,'Clearly labelled synthetic demo history',?,'approved',datetime('now'))",(assessment_id,grade5_teacher_id)).lastrowid
                for qnum in range(1,5):
                    con.execute("INSERT INTO assessment_questions(assessment_id,version_id,question_number,question_type,prompt,max_marks,difficulty,answer_key,answer_key_verified) VALUES(?,?,?,'short_answer',?,25,'moderate','Teacher-reviewed demo answer',1)",(assessment_id,version_id,qnum,f"Synthetic demo {subject_label} question {qnum} (25 marks)"))
            for cohort_student_id,enrollment_id,first,last,scores in cohort:
                score=float(scores[subject_index])
                con.execute("INSERT OR IGNORE INTO assessment_results(assessment_id,student_id,enrollment_id,result_status,total_marks,max_marks,percentage,rank_in_section,submitted_at,finalized) VALUES(?,?,?,'finalized',?,100,?,NULL,?,1)",(assessment_id,cohort_student_id,enrollment_id,score,score,exam_date))
            ranked=con.execute("SELECT id,RANK() OVER (ORDER BY percentage DESC) rank_no FROM assessment_results WHERE assessment_id=? AND finalized=1 AND result_status='finalized'",(assessment_id,)).fetchall()
            for result_row in ranked: con.execute("UPDATE assessment_results SET rank_in_section=? WHERE id=?",(result_row["rank_no"],result_row["id"]))
        for cohort_student_id,_,first,last,_ in cohort:
            for day in range(1,26):
                attendance_date=(dt.date(2026,9,20)+dt.timedelta(days=day-1)).isoformat()
                absent=day in ({6,17} if cohort_student_id==anika_id else {((cohort_student_id%20)+1)})
                status="absent" if absent else "present"
                con.execute("INSERT OR IGNORE INTO attendance(school_id,student_id,class_section_id,attendance_date,status,marked_by_teacher_id,note) VALUES(?,?,?,?,?,?,?)",(school_id,cohort_student_id,class_ids["5B"],attendance_date,status,grade5_teacher_id,"Synthetic demo attendance"))
        parent_user=user("parent.demo@schoolos.test","Aarav and Anika's Parent")
        p=one("SELECT id FROM parents WHERE school_id=? AND parent_code='DEMO-PARENT-001'",(school_id,))
        if p:
            parent_id=p["id"]
            con.execute("UPDATE parents SET user_id=?,first_name='Aarav and Anika',last_name='Parent',email='parent.demo@schoolos.test' WHERE id=?",(parent_user,parent_id))
        else:
            parent_id=con.execute("INSERT INTO parents(school_id,user_id,parent_code,first_name,last_name,email,phone) VALUES(?,?,?,?,?,?,?)",(school_id,parent_user,'DEMO-PARENT-001','Aarav and Anika','Parent','parent.demo@schoolos.test','+91-90000-00000')).lastrowid
        account("parent.demo@schoolos.test","Parent-Demo-2026!","parent",parent_id)
        con.execute("INSERT OR IGNORE INTO parent_student_links(parent_id,student_id,relationship,can_view_academics,can_view_attendance,can_receive_messages) VALUES(?,?,'parent/guardian',1,1,1)",(parent_id,student_id))
        con.execute("INSERT OR IGNORE INTO parent_student_links(parent_id,student_id,relationship,can_view_academics,can_view_attendance,can_receive_messages) VALUES(?,?,'parent/guardian',1,1,1)",(parent_id,anika_id))
        # Meaningful demo topic rows are explicitly labelled synthetic; they are not presented as verified curriculum.
        topic_rows=con.execute("SELECT id,topic_name FROM curriculum_catalog WHERE grade_id=8 AND subject_id=? ORDER BY id LIMIT 3",(science_id,)).fetchall()
        if not topic_rows:
            topic_rows=con.execute("SELECT id,topic_name FROM curriculum_catalog WHERE grade_id=8 ORDER BY id LIMIT 3").fetchall()
        # Create four published subject results so student/parent screens share one result source.
        subject_names=[("MATH",86),("SCI",78),("ENG",91),("SOC",82)]
        for code,score in subject_names:
            sub=one("SELECT id FROM subjects WHERE subject_code=?",(code,))
            if not sub: continue
            sid=sub["id"]
            # Reuse the existing published assessment for this class/subject; do not inflate
            # school-wide assessment counts or create a disconnected parallel sample assessment.
            ar=one("""SELECT a.id FROM assessments a
                WHERE a.school_id=? AND a.class_section_id=? AND a.subject_id=?
                  AND a.academic_year_id=? AND a.status='published'
                ORDER BY a.scheduled_date DESC,a.id DESC LIMIT 1""",(school_id,class_ids["8A"],sid,year_id))
            if not ar:
                continue
            aid=ar["id"]
            result=one("SELECT id FROM assessment_results WHERE assessment_id=? AND student_id=?",(aid,student_id))
            if not result:
                con.execute("INSERT INTO assessment_results(assessment_id,student_id,enrollment_id,result_status,total_marks,max_marks,percentage,rank_in_section,submitted_at,finalized) VALUES(?,?,?,'finalized',?,100,?,6,date('now'),1)",(aid,student_id,enrollment_id,score,score))
        # Attendance history with 96% rate: 24 present + 1 absent; repeated seed is idempotent.
        for day in range(1,26):
            date=(dt.date(2026,9,20)+dt.timedelta(days=day-1)).isoformat()
            status='absent' if day==21 else 'present'
            con.execute("INSERT OR IGNORE INTO attendance(school_id,student_id,class_section_id,attendance_date,status,marked_by_teacher_id,note) VALUES(?,?,?,?,?,?,?)",(school_id,student_id,class_ids["8A"],date,status,teacher_id,"Synthetic demo attendance" if status=='absent' else None))
        # Persist one connected revision task and one doubt for the teacher/student pair.
        topic=topic_rows[0] if topic_rows else None
        if topic:
            con.execute("UPDATE curriculum_catalog SET topic_name=CASE WHEN topic_name LIKE 'Demo topic %' THEN 'Separation methods (synthetic demo topic)' ELSE topic_name END WHERE id=?",(topic["id"],))
            baseline=one("SELECT id FROM assessments WHERE school_id=? AND class_section_id=? AND subject_id=? AND academic_year_id=? AND status='published' ORDER BY scheduled_date DESC,id DESC LIMIT 1",(school_id,class_ids["8A"],science_id,year_id))
            con.execute("INSERT INTO revision_tasks(student_id,teacher_id,baseline_assessment_id,curriculum_topic_id,title,rule_reason,assigned_date,due_date,status) SELECT ?,?,?,?,?,?,date('now'),'2026-10-24','assigned' WHERE NOT EXISTS (SELECT 1 FROM revision_tasks WHERE student_id=? AND teacher_id=? AND title='Separation methods — 10-minute recap')",(student_id,teacher_id,baseline["id"] if baseline else None,topic["id"],"Separation methods — 10-minute recap","Synthetic demo task linked to the student and assigned teacher",student_id,teacher_id))
            con.execute("INSERT OR IGNORE INTO student_doubts(student_id,teacher_id,curriculum_topic_id,question_text,status,submitted_at) SELECT ?,?,?,?,'open',datetime('now') WHERE NOT EXISTS (SELECT 1 FROM student_doubts WHERE student_id=? AND teacher_id=? AND question_text=?)",(student_id,teacher_id,topic["id"],"How do I decide which separation method to use?",student_id,teacher_id,"How do I decide which separation method to use?"))
        # Persistent principal tasks, teacher daily plan and student self-goal are shared DB records.
        todo_rows=[
            ("Review Class 8 term-wise performance","Myself","2026-10-20"),
            ("Follow up attendance below 75%","Class coordinator","2026-10-21"),
            ("Confirm two pending marks registers","Class teacher","2026-10-16"),
        ]
        for title,owner,due in todo_rows:
            con.execute("INSERT INTO school_todos(school_id,title,owner,due_date,is_done) SELECT ?,?,?,?,0 WHERE NOT EXISTS (SELECT 1 FROM school_todos WHERE school_id=? AND title=?)",(school_id,title,owner,due,school_id,title))
        con.execute("INSERT INTO teacher_daily_plans(teacher_id,plan_date,plan_text) SELECT ?,date('now'),? WHERE NOT EXISTS (SELECT 1 FROM teacher_daily_plans WHERE teacher_id=? AND plan_date=date('now'))",(teacher_id,"Review Separation methods; check FA2 Science marks; answer assigned-class doubts.",teacher_id))
        con.execute("INSERT INTO student_revision_goals(student_id,topic_text,due_date,is_done) SELECT ?,?,date('now','+1 day'),0 WHERE NOT EXISTS (SELECT 1 FROM student_revision_goals WHERE student_id=? AND topic_text=?)",(student_id,"Decimal word problems",student_id,"Decimal word problems"))
        # Approved updates belong to this parent/child and therefore appear in parent update pages.
        for title,body in [
            ("Good progress in English","Aarav is participating consistently. Keep encouraging 15 minutes of reading each day."),
            ("Maths revision assigned","A short revision activity on fractions is available in Aarav's student view.")
        ]:
            con.execute("INSERT OR IGNORE INTO school_updates(school_id,student_id,parent_id,author_teacher_id,title,body,status,created_at,approved_at) SELECT ?,?,?,?,?,?,'approved',date('2026-10-14'),date('2026-10-14') WHERE NOT EXISTS (SELECT 1 FROM school_updates WHERE school_id=? AND student_id=? AND title=?)",(school_id,student_id,parent_id,teacher_id,title,body,school_id,student_id,title))
        con.commit()
        # Return integrity facts and demo entity mapping for audit.
        print("Demo relational seed complete.")
        print("teacher_id",teacher_id,"student_id",student_id,"parent_id",parent_id,"anika_id",anika_id,"class_ids",class_ids)
        print("integrity",con.execute("PRAGMA integrity_check").fetchone()[0],"fk_violations",len(con.execute("PRAGMA foreign_key_check").fetchall()))
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

if __name__ == "__main__":
    main()
