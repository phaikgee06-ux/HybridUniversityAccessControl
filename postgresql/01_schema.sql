-- 01_schema.sql
-- Setup A / Setup B: PostgreSQL schema for university_db.
-- Run as the setup administrator (postgres), connected to university_db:
--   psql -U postgres -d university_db -f postgresql/01_schema.sql
--
-- Mirrors mongodb/01_collections.js and mongodb/02_indexes.js:
--   same five collections/tables, same CSV columns, and the same
--   academic_records indexes (unique record_id, unique (student_id, course_id),
--   student_id, course_id).
-- record_id is INTEGER (not SERIAL) because the IDs come from the shared CSV files.

\set ON_ERROR_STOP on

CREATE TABLE students (
    student_id   VARCHAR(10) PRIMARY KEY,
    student_name VARCHAR(50) NOT NULL
);

CREATE TABLE lecturers (
    lecturer_id   VARCHAR(10) PRIMARY KEY,
    lecturer_name VARCHAR(50) NOT NULL
);

CREATE TABLE courses (
    course_id   VARCHAR(10) PRIMARY KEY,
    course_name VARCHAR(50) NOT NULL
);

CREATE TABLE teaching_assignments (
    lecturer_id VARCHAR(10) NOT NULL REFERENCES lecturers (lecturer_id),
    course_id   VARCHAR(10) NOT NULL REFERENCES courses (course_id),
    PRIMARY KEY (lecturer_id, course_id)
);

CREATE TABLE academic_records (
    record_id  INTEGER     PRIMARY KEY,                               -- unique record_id
    student_id VARCHAR(10) NOT NULL REFERENCES students (student_id),
    course_id  VARCHAR(10) NOT NULL REFERENCES courses (course_id),
    grade      CHAR(1)     NOT NULL CHECK (grade IN ('A', 'B', 'C', 'D', 'F')),
    CONSTRAINT academic_records_student_course_key UNIQUE (student_id, course_id)
);

-- Same as MongoDB's single-field indexes on student_id and course_id.
CREATE INDEX academic_records_student_id_idx ON academic_records (student_id);
CREATE INDEX academic_records_course_id_idx  ON academic_records (course_id);

\echo 'Schema created. Tables:'
\dt
\echo 'Indexes on academic_records:'
\di academic_records*
