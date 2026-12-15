-- 03_rls_policies.sql
-- Setup B: Hybrid RBAC + Row-Level Security (RLS) policies.
-- Run as the setup administrator (postgres), connected to university_db, after 02_rbac.sql:
--   psql -U postgres -d university_db -f postgresql/03_rls_policies.sql
--
-- This file only CREATES the policies. They have no effect until RLS is switched on
-- with switch_to_b.sql. switch_to_a.sql switches RLS off again (Setup A).
--
-- Record-level rules (same intent as mongodb/04_hybrid.js):
--   admin_role    -> all records
--   lecturer_role -> records of courses the lecturer is assigned to (read live from teaching_assignments)
--   student_role  -> the student's own records
-- Difference from MongoDB Setup D: the lecturer rule reads teaching_assignments at query time,
-- so a reassignment takes effect immediately, without updating any roles.
--
-- Why "current_user::text COLLATE "default"": current_user has type name, whose
-- collation is "C". Comparing it directly with the VARCHAR columns (policy v1) is
-- correct but cannot use the student_id index, so every query scanned the whole
-- table. Casting to text with the database's default collation (policy v2) lets the
-- planner use academic_records_student_id_idx. Checked with EXPLAIN.

\set ON_ERROR_STOP on

CREATE POLICY admin_all ON academic_records
    FOR ALL TO admin_role
    USING (true) WITH CHECK (true);

CREATE POLICY lecturer_own_courses ON academic_records
    FOR SELECT TO lecturer_role
    USING (course_id IN (SELECT ta.course_id
                         FROM teaching_assignments ta
                         WHERE ta.lecturer_id = (current_user::text COLLATE "default")));

CREATE POLICY student_own_records ON academic_records
    FOR SELECT TO student_role
    USING (student_id = (current_user::text COLLATE "default"));

\echo 'Policies created (inactive until switch_to_b.sql):'
SELECT policyname, roles, cmd, qual FROM pg_policies WHERE tablename = 'academic_records';
