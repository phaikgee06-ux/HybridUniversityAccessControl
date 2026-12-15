-- switch_to_b.sql
-- Switch to Setup B: hybrid RBAC + row-level security (policies from 03_rls_policies.sql apply).
-- Run as the setup administrator (postgres), connected to university_db.
\set ON_ERROR_STOP on
ALTER TABLE academic_records ENABLE ROW LEVEL SECURITY;
SELECT relname, relrowsecurity AS rls_enabled FROM pg_class WHERE relname = 'academic_records';
\echo 'Now in Setup B (RBAC + RLS).'
