-- upgrade_policies_v2.sql
-- Replaces the policy v1 conditions (created by the first version of 03_rls_policies.sql)
-- with the index-friendly v2 conditions. Same rows are allowed; only the plan changes.
-- Run once as the setup administrator (postgres), connected to university_db.
\set ON_ERROR_STOP on
ALTER POLICY lecturer_own_courses ON academic_records
    USING (course_id IN (SELECT ta.course_id
                         FROM teaching_assignments ta
                         WHERE ta.lecturer_id = (current_user::text COLLATE "default")));
ALTER POLICY student_own_records ON academic_records
    USING (student_id = (current_user::text COLLATE "default"));
SELECT policyname, roles, cmd, qual FROM pg_policies WHERE tablename = 'academic_records';
