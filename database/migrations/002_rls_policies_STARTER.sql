
-- SchoolOS AI v3 RLS starter policies.
-- IMPORTANT: These policies are design artifacts and have NOT been executed against Supabase.
-- Before use: map Supabase Auth users to users.auth_user_id, review grants, test in a disposable project.
CREATE OR REPLACE FUNCTION schoolos_current_user_id() RETURNS INTEGER
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public AS $$
  SELECT id FROM users WHERE auth_user_id = auth.uid() LIMIT 1
$$;
CREATE OR REPLACE FUNCTION schoolos_has_role(wanted_role TEXT) RETURNS BOOLEAN
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public AS $$
  SELECT EXISTS (
    SELECT 1 FROM user_roles ur JOIN roles ro ON ro.id=ur.role_id
    WHERE ur.user_id=schoolos_current_user_id() AND ro.role_code=wanted_role
  )
$$;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE parents ENABLE ROW LEVEL SECURITY;
ALTER TABLE student_user_links ENABLE ROW LEVEL SECURITY;
ALTER TABLE teachers ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE school_memberships ENABLE ROW LEVEL SECURITY;
ALTER TABLE students ENABLE ROW LEVEL SECURITY;
ALTER TABLE parent_student_links ENABLE ROW LEVEL SECURITY;
ALTER TABLE assessment_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE attendance ENABLE ROW LEVEL SECURITY;
ALTER TABLE revision_tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE assessments ENABLE ROW LEVEL SECURITY;
ALTER TABLE schools ENABLE ROW LEVEL SECURITY;

CREATE POLICY school_select_members ON schools FOR SELECT USING (
  EXISTS (SELECT 1 FROM school_memberships sm WHERE sm.school_id=schools.id AND sm.user_id=schoolos_current_user_id())
);
CREATE POLICY students_read_scoped ON students FOR SELECT USING (
  (schoolos_has_role('owner') OR schoolos_has_role('admin')) AND EXISTS
    (SELECT 1 FROM school_memberships sm WHERE sm.user_id=schoolos_current_user_id() AND sm.school_id=students.school_id)
  OR EXISTS (
    SELECT 1 FROM parent_student_links psl JOIN parents p ON p.id=psl.parent_id
    WHERE psl.student_id=students.id AND p.user_id=schoolos_current_user_id()
      AND psl.can_view_academics=1
  )
  OR EXISTS (SELECT 1 FROM student_user_links sul WHERE sul.student_id=students.id AND sul.user_id=schoolos_current_user_id())
  OR EXISTS (
    SELECT 1 FROM enrollments e JOIN teacher_assignments ta ON ta.class_section_id=e.class_section_id
    JOIN teachers t ON t.id=ta.teacher_id
    WHERE e.student_id=students.id AND t.user_id=schoolos_current_user_id()
  )
);
CREATE POLICY parent_links_read_scoped ON parent_student_links FOR SELECT USING (
  EXISTS (SELECT 1 FROM parents p WHERE p.id=parent_student_links.parent_id AND p.user_id=schoolos_current_user_id())
  OR EXISTS (
    SELECT 1 FROM parents p JOIN school_memberships sm ON sm.school_id=p.school_id
    WHERE p.id=parent_student_links.parent_id AND sm.user_id=schoolos_current_user_id()
      AND (schoolos_has_role('owner') OR schoolos_has_role('admin'))
  )
);
CREATE POLICY student_user_links_read_scoped ON student_user_links FOR SELECT USING (
  user_id=schoolos_current_user_id()
  OR EXISTS (SELECT 1 FROM students s JOIN school_memberships sm ON sm.school_id=s.school_id
             WHERE s.id=student_user_links.student_id AND sm.user_id=schoolos_current_user_id()
               AND (schoolos_has_role('owner') OR schoolos_has_role('admin')))
);
CREATE POLICY assessment_results_read_scoped ON assessment_results FOR SELECT USING (
  EXISTS (SELECT 1 FROM assessments a JOIN class_sections cs ON cs.id=a.class_section_id
          JOIN school_memberships sm ON sm.school_id=a.school_id
          WHERE a.id=assessment_results.assessment_id AND sm.user_id=schoolos_current_user_id()
            AND (schoolos_has_role('owner') OR schoolos_has_role('admin')))
  OR EXISTS (SELECT 1 FROM parent_student_links psl JOIN parents p ON p.id=psl.parent_id
             WHERE psl.student_id=assessment_results.student_id AND p.user_id=schoolos_current_user_id()
               AND psl.can_view_academics=1)
  OR EXISTS (SELECT 1 FROM student_user_links sul WHERE sul.student_id=assessment_results.student_id AND sul.user_id=schoolos_current_user_id())
  OR EXISTS (SELECT 1 FROM assessments a JOIN teacher_assignments ta ON ta.class_section_id=a.class_section_id
             JOIN teachers t ON t.id=ta.teacher_id WHERE a.id=assessment_results.assessment_id
             AND t.user_id=schoolos_current_user_id())
);
CREATE POLICY attendance_read_scoped ON attendance FOR SELECT USING (
  ((schoolos_has_role('owner') OR schoolos_has_role('admin')) AND EXISTS
    (SELECT 1 FROM school_memberships sm WHERE sm.school_id=attendance.school_id AND sm.user_id=schoolos_current_user_id()))
  OR EXISTS (SELECT 1 FROM parent_student_links psl JOIN parents p ON p.id=psl.parent_id
             WHERE psl.student_id=attendance.student_id AND p.user_id=schoolos_current_user_id()
               AND psl.can_view_attendance=1)
  OR EXISTS (SELECT 1 FROM student_user_links sul WHERE sul.student_id=attendance.student_id AND sul.user_id=schoolos_current_user_id())
  OR EXISTS (SELECT 1 FROM teacher_assignments ta JOIN teachers t ON t.id=ta.teacher_id
             WHERE ta.class_section_id=attendance.class_section_id AND t.user_id=schoolos_current_user_id())
);
CREATE POLICY revision_tasks_read_scoped ON revision_tasks FOR SELECT USING (
  EXISTS (SELECT 1 FROM students s JOIN school_memberships sm ON sm.school_id=s.school_id
          WHERE s.id=revision_tasks.student_id AND sm.user_id=schoolos_current_user_id()
            AND (schoolos_has_role('owner') OR schoolos_has_role('admin')))
  OR EXISTS (SELECT 1 FROM parent_student_links psl JOIN parents p ON p.id=psl.parent_id
             WHERE psl.student_id=revision_tasks.student_id AND p.user_id=schoolos_current_user_id()
               AND psl.can_view_academics=1)
  OR EXISTS (SELECT 1 FROM student_user_links sul WHERE sul.student_id=revision_tasks.student_id AND sul.user_id=schoolos_current_user_id())
  OR EXISTS (SELECT 1 FROM teachers t WHERE t.id=revision_tasks.teacher_id AND t.user_id=schoolos_current_user_id())
);
CREATE POLICY assessments_read_scoped ON assessments FOR SELECT USING (
  ((schoolos_has_role('owner') OR schoolos_has_role('admin')) AND EXISTS
    (SELECT 1 FROM school_memberships sm WHERE sm.school_id=assessments.school_id AND sm.user_id=schoolos_current_user_id()))
  OR EXISTS (SELECT 1 FROM teacher_assignments ta JOIN teachers t ON t.id=ta.teacher_id
             WHERE ta.class_section_id=assessments.class_section_id AND t.user_id=schoolos_current_user_id())
  OR EXISTS (SELECT 1 FROM enrollments e JOIN student_user_links sul ON sul.student_id=e.student_id
             WHERE e.class_section_id=assessments.class_section_id AND sul.user_id=schoolos_current_user_id())
  OR EXISTS (SELECT 1 FROM enrollments e JOIN parent_student_links psl ON psl.student_id=e.student_id
             JOIN parents p ON p.id=psl.parent_id WHERE e.class_section_id=assessments.class_section_id
             AND p.user_id=schoolos_current_user_id())
);

-- Default-deny reminder: users, parents, teachers, user_roles and school_memberships have RLS enabled above.
-- No broad SELECT policy is supplied for these tables. Add narrowly scoped policies only after review.
