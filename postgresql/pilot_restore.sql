-- pilot_restore.sql
-- Restore the pilot "original" state (same as datasets/pilot/teaching_assignments.csv):
--   L001 -> C001, L002 -> C002 and C003.
-- Only valid while the pilot dataset is loaded. Run as the setup administrator (postgres).
\set ON_ERROR_STOP on
BEGIN;
DO $$ BEGIN
  IF (SELECT count(*) FROM students) <> 3 THEN
    RAISE EXCEPTION 'Pilot dataset is not loaded; no change made.';
  END IF;
END $$;
DELETE FROM teaching_assignments;
INSERT INTO teaching_assignments (lecturer_id, course_id) VALUES
  ('L001', 'C001'), ('L002', 'C002'), ('L002', 'C003');
COMMIT;
SELECT * FROM teaching_assignments ORDER BY lecturer_id, course_id;
