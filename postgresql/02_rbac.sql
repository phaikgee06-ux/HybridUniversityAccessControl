-- 02_rbac.sql
-- Setup A: Role-Based Access Control (RBAC only).
-- Run as the setup administrator (postgres), connected to university_db:
--   psql -U postgres -d university_db -f postgresql/02_rbac.sql
--
-- Mirrors mongodb/03_rbac.js:
--   lecturer_role -> read academic_records and teaching_assignments
--   student_role  -> read academic_records
--   uni_admin     -> read/write all tables (MongoDB: readWrite on university_db)
--   test users L001, L002, S00001, S00002 with the same names as in MongoDB.
-- The user names are quoted so PostgreSQL keeps them in upper case
-- (current_user returns exactly 'L001', 'S00001', ...).
-- Passwords are NOT stored in this file: set them afterwards with \password.

\set ON_ERROR_STOP on

CREATE ROLE admin_role    NOLOGIN;
CREATE ROLE lecturer_role NOLOGIN;
CREATE ROLE student_role  NOLOGIN;

GRANT CONNECT ON DATABASE university_db TO admin_role, lecturer_role, student_role;
GRANT USAGE ON SCHEMA public TO admin_role, lecturer_role, student_role;

GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO admin_role;
GRANT SELECT ON academic_records, teaching_assignments TO lecturer_role;
GRANT SELECT ON academic_records TO student_role;

CREATE ROLE uni_admin LOGIN IN ROLE admin_role;
CREATE ROLE "L001"    LOGIN IN ROLE lecturer_role;
CREATE ROLE "L002"    LOGIN IN ROLE lecturer_role;
CREATE ROLE "S00001"  LOGIN IN ROLE student_role;
CREATE ROLE "S00002"  LOGIN IN ROLE student_role;

\echo 'Roles created. Now set a password for each test user with:'
\echo '  \\password uni_admin   \\password "L001"   \\password "L002"   \\password "S00001"   \\password "S00002"'
\du
