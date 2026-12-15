-- switch_to_a.sql
-- Switch to Setup A: RBAC only (row-level security OFF; policies are kept but ignored).
-- Run as the setup administrator (postgres), connected to university_db.
\set ON_ERROR_STOP on
ALTER TABLE academic_records DISABLE ROW LEVEL SECURITY;
SELECT relname, relrowsecurity AS rls_enabled FROM pg_class WHERE relname = 'academic_records';
\echo 'Now in Setup A (RBAC only).'
