# Reproduction and Experiment Notes – Member 1 (PostgreSQL)

SEG2102 Final Assessment – Hybrid RBAC + record-level access control for a university database.
Part 1: reproduction of the base paper's PostgreSQL experiments. Part 2: PostgreSQL Setup A (RBAC only) and Setup B (RBAC + Row-Level Security).
All numbers below are computed from the CSV files produced by these runs. Passwords are not recorded here.

---

## Machine and software

| Item | Value |
|---|---|
| CPU | AMD Ryzen 7 9700X, 8 cores, 3.80 GHz |
| RAM | 32 GB (5600 MT/s) |
| Storage | 932 GB SSD |
| OS | Windows 11 Pro (build 10.0.26300.10251) |
| PostgreSQL | 17.12 (x86_64-windows, compiled by msvc-19.44.35230, 64-bit) |
| Python (base paper code) | CPython 3.10.22, managed by uv 0.13.15 (4beab0863 2026-12-12 x86_64-pc-windows-msvc) |

Base paper used: MSI laptop, Intel i7-10750H, 16 GB RAM, NVMe SSD, Windows 11, PostgreSQL 17.4. PostgreSQL 17.12 is a later minor release of the same major version (17).

Background processes during the runs: antivirus (Endpoint Protection Service, ~5% CPU observed); Steam, Epic Games Launcher, Razer and OneDrive open but idle.

---

# Part 1 – Base paper reproduction

**Paper:** M. C. Hansen, P. Tözün and M. Hentschel, "Benchmarking Role-Based Access Control in Data Management Systems," in *Performance Evaluation and Benchmarking (TPCTC 2025)*, LNCS vol. 16261, Springer, 2026, pp. 20–36, doi:10.1007/978-3-032-18070-4_2.

**Scope:** the paper's local (on-premise) PostgreSQL experiments: the Create test and the Select test for wide, deep and balanced role hierarchies. MariaDB, Snowflake and the cloud (EC2/RDS) setups were not reproduced.

## Step 4a – Separate reproduction instance
- Created with: `initdb -D "%USERPROFILE%\pg_repro" -U postgres -A scram-sha-256 -W`
- Data folder: `C:\Users\User\pg_repro`; port **5433**. The main PostgreSQL instance (port 5432) was not touched.
- Default settings kept (as reported by initdb): max_connections = 100, shared_buffers = 128MB, time zone Asia/Kuala_Lumpur, locale English_United States.1252, encoding WIN1252, data page checksums disabled.
- Started with: `pg_ctl -D "%USERPROFILE%\pg_repro" -o "-p 5433" -l "%USERPROFILE%\pg_repro\log.txt" start`
- Screenshot: 04_05_initdb_and_server_started.png

## Step 4b – Test database setup
- Same setup as the authors' `sql/setup_sql.py`:
  `CREATE ROLE Role0; GRANT Role0 TO postgres; CREATE TABLE FOO (website_name VARCHAR(25) NOT NULL, server_name VARCHAR(20), creation_date DATE); INSERT INTO FOO VALUES ('example.com', 'server01', '2024-11-06');`
- All four statements succeeded; `\du` showed postgres (superuser) and role0 (cannot login).
- Note: the paper describes the access-test table as empty (p. 7), but the authors' code inserts one row. The code was followed.
- psql showed a console code page warning (437 vs 1252); it only affects how special characters are displayed and does not affect the benchmark.
- Screenshot: 06_setup_sql_and_du.png

## Step 4c – Authors' code and Python environment
- Code: github.com/MaCoHa/Study_of_Role-Based_Access_Control_Mechanisms, commit **e11eb56506e35382ce975ed1a85698eb4c140a3e** (5 Jun 2025), downloaded as a ZIP of that exact commit.
- The repository now appears under the account MadsCornelius-H (the old link redirects there); same commit, so the code is identical.
- The repository has no LICENSE file, so the code is not re-uploaded to our GitHub; it is linked instead.
- `uv sync` installed 41 packages (42 resolved) from the authors' `uv.lock`, with no errors. Python 3.10 is pinned by the authors' `.python-version`.
- Key versions: psycopg2 2.9.10, psycopg2-binary 2.9.10, mariadb 1.1.12, snowflake-connector-python 3.14.0, python-dotenv 1.0.1, pandas 2.2.3.
- Screenshots: 07_uv_sync.png, 08_github_commit.png

## Step 4d – Connection settings
- Created `.env` by copying the authors' `.env.temp` (as their README instructs).
- Filled in only the local PostgreSQL settings: port 5433, user postgres, database postgres. `.env` is NOT uploaded.
- Snowflake and MariaDB settings left as placeholders (not used).
- Connection test with the authors' `utils.postgres_config()`: connected to port 5433 and read the FOO row.
- Screenshot: 09_connection_test.png

## Step 4e – Changes needed to run the authors' code
The code at commit e11eb56 could not run as published:
1. `run_benchmarks.py` imports `benchmark.create_processed` and `connection_testing`, which do not exist in the repository.
2. Its experiments list contains a stray `"""..."""` string (plotting code), which breaks the loop that unpacks `(title, experiment)`.
   - Fix for 1 and 2: `run_benchmarks.py` left unchanged. Created `run_postgres_local.py` with the same settings and the 6 local PostgreSQL experiments copied verbatim (original lines 9–14 and 50–57).
3. `Select_tests/create_trees.py`, `balanced_tree()`: returned tuples (`return front, 0` and `return 0,`) instead of numbers, which crashes the balanced Select test. Changed to `return front` and `return 0` (the same as `wide_tree()` and `deep_tree()`).

Settings unchanged from the paper: repetitions = 2, time limit = 15 min, select repetitions = 5, tree sizes = 1,000 / 10,000 / 100,000.
- Screenshot: 10_create_trees_fix.png

## Step 4f – Benchmark run
- Server restarted cleanly (pg_ctl stop / start) immediately before the run.
- Command (from `Performace_test`): `uv run run_postgres_local.py`
- Start: 15 Dec 2026, 5:29:39 PM. End: 7:47:57 PM. Total ~2 h 18 min. **No errors.**
- Experiment start times (from the `test_id` column of each CSV):

| # | Experiment | Started |
|---|---|---|
| 1 | Wide tree – Create | 17:29:46 |
| 2 | Deep tree – Create | 18:14:52 |
| 3 | Balanced tree – Create | 19:00:05 |
| 4 | Wide tree – Select | 19:45:05 |
| 5 | Deep tree – Select | 19:45:57 |
| 6 | Balanced tree – Select | 19:46:46 |

- Each Create test took ~45 min (2 × 15 min creating roles + ~7.5 min deleting them after each round).
- All three Select tests reached 1,000 / 10,000 / 100,000 roles within the time limit (no aborted sizes).
- Screenshots: 11_run_start.png, 12_run_end.png

## Step 4g – Results
Files: 6 CSVs in `Performace_test\benchmark` (see 13_benchmark_files.png). Test server stopped after the run (14_server_stopped.png).
Computed tables: `table1_reproduction_comparison.csv`, `create_test_summary.csv`.

### Select test (paper's Table 1) – median of 5 runs, ms (mine / paper)

| Query | Hierarchy | 1,000 | 10,000 | 100,000 |
|---|---|---|---|---|
| SELECT * FROM foo | Deep | 0.129 / 0.28 | 0.131 / 0.22 | 0.223 / 0.24 |
| SELECT * FROM foo | Wide | 0.090 / 0.18 | 0.175 / 0.27 | 0.131 / 0.28 |
| SELECT * FROM foo | Balanced | 0.095 / 0.26 | 0.100 / 0.24 | 0.141 / 0.23 |
| SHOW ROLES (SELECT * FROM pg_roles) | Deep | 0.892 / 1.41 | 5.534 / 7.53 | 53.365 / 69.57 |
| SHOW ROLES (SELECT * FROM pg_roles) | Wide | 0.790 / 0.95 | 6.182 / 7.08 | 52.729 / 71.16 |
| SHOW ROLES (SELECT * FROM pg_roles) | Balanced | 0.914 / 1.39 | 5.456 / 7.73 | 53.185 / 71.56 |

- SELECT stays flat, unaffected by hierarchy size or shape: same trend as the paper.
- The role lookup grows ~10× per 10× roles: same trend as the paper. My absolute values are lower.
- All sizes completed for all three trees (the paper leaves cells blank where creation took > 15 min).
- The first of the 5 runs is always much slower (cold start, up to ~153 ms for SELECT at 100k); the median removes this, as in the paper.

### Create test

| Hierarchy | Roles created (round 1 / 2) | Median CREATE ROLE (ms) | Median GRANT (ms) | Median gap between statements (ms) | Deletion phase (s) |
|---|---|---|---|---|---|
| Wide | 91,694 / 94,041 | 0.185 / 0.181 | 0.200 / 0.196 | 4.62 / 4.58 | 450 / 456 |
| Deep | 96,539 / 95,408 | 0.179 / 0.195 | 0.193 / 0.208 | 4.58 / 4.66 | 461 / 452 |
| Balanced | 95,225 / 94,636 | 0.186 / 0.247 | 0.199 / 0.263 | 4.64 / 4.68 | 454 / 445 |

- Per-statement latency (~0.18–0.26 ms) is close to the paper's ~0.22 ms and stays steady as the hierarchy grows.
- Only ~92,000–97,000 roles were created per 15 min, versus ~900,000 in the paper (Fig. 3).
- Measured: ~4.6 ms passes between one statement ending and the next starting, outside the timed part. The authors' code opens and appends to the CSV log after every statement. **The cause of the 4.6 ms on this machine is not verified**; possible factors are opening the log file for every write on Windows, and the antivirus scanning the growing log file.
- Role deletion took ~7.5 min per round. The paper does not report deletion times or total run times.
- Authors' code issue: deep-tree deletion rows are labelled "Wide_tree" in the log (`create_deep_role_tree.py` passes "Wide_tree" to `remove_roles_log`).
- Exact timings are not expected to match the paper (different hardware, PostgreSQL 17.12 vs 17.4, background processes). The reproduction compares trends and orders of magnitude, using medians as in the paper.
- Screenshots: 13_benchmark_files.png, 14_server_stopped.png

---

# Part 2 – PostgreSQL Setup A (RBAC only) and Setup B (RBAC + RLS)

Team repository: github.com/phaikgee06-ux/HybridUniversityAccessControl. Scripts in `postgresql/` (see `postgresql/README.md`).
Main PostgreSQL instance, port 5432, database `university_db`. Measurement only by the team's `benchmarks/run.py` (5 warm-up + 30 measured runs for P01/P02; 1 run per pilot case), started by `postgresql/run_pg_batch.py`. Both setups query the same object, `public.academic_records`.

## One-time setup
- Created `university_db`; ran `01_schema.sql`, `02_rbac.sql`, `03_rls_policies.sql` without errors.
  - 5 tables; on academic_records: primary key on record_id (INTEGER, from the CSVs), unique (student_id, course_id), indexes on student_id and course_id (same as MongoDB).
  - Roles admin_role, lecturer_role, student_role; users uni_admin, L001, L002, S00001, S00002 (same names as MongoDB).
  - 3 policies: admin_all, lecturer_own_courses, student_own_records.
- Set passwords for the 5 test users (test passwords, not recorded). Login test as L001 succeeded.
- Screenshots: 15_schema.png, 16_rbac_roles.png, 17_rls_policies.png, 18_login_test.png

## Policy v1 -> v2 (ablation)
- v1: the student and lecturer rules compared `current_user` (type `name`, collation "C") directly with the VARCHAR columns. Results were correct, but EXPLAIN showed a full table scan (the student_id index was not used).
- v2: `current_user::text COLLATE "default"`. EXPLAIN shows `Index Scan using academic_records_student_id_idx` (execution 0.065 ms).
- Applied with `upgrade_policies_v2.sql`. v1 raw results kept in `results/postgresql/policy_v1/` (not part of the main results). Pilot and all 3 sizes re-run with v2.
- Screenshots: 19_pilot_setup_A_v1.png, 20_pilot_setup_B_v1.png, 21_perf_1000_v1.png, 22_perf_10000_v1.png, 23_perf_50000_v1.png, 24_policies_v2.png, 25_explain_index_scan.png

| Setup B, median ms | Size | v1 | v2 |
|---|---|---|---|
| S00001 P02 | 1,000 | 0.240 | 0.034 |
| S00001 P02 | 10,000 | 2.101 | 0.033 |
| S00001 P02 | 50,000 | 20.813 | 0.033 |
| L001 P02 | 50,000 | 18.095 | 17.720 |

Lecturer queries barely change: they return ~20% of all records, so a full scan is reasonable either way.

## Pilot (T01–T12), policy v2
- Dataset: pilot (SHA-256 checks passed).
- Setup A (RBAC only): T01 and T10 match; all others mismatch (lecturers and students see too many records).
- Setup B (RBAC + RLS): all 12 match, in both the original and the reassigned state.
- The reassignment worked in Setup B without changing any roles (the policy reads teaching_assignments at query time).
- Same match/mismatch pattern as MongoDB Setups C and D.
- Screenshot: 26_pilot_v2.png

## Performance (P01/P02), policy v2 – median ms
All datasets passed the SHA-256 and integrity checks. Setup A P02 = mismatch (returns all records); Setup B P01 and P02 = match at every size.

| Size | Principal | A P01 | B P01 | A P02 (rows) | B P02 (rows) |
|---|---|---|---|---|---|
| 1,000 | L001 | 0.033 | 0.041 | 0.524 (4,000) | 0.361 (798) |
| 1,000 | S00001 | 0.044 | 0.033 | 0.500 (4,000) | 0.034 (4) |
| 10,000 | L001 | 0.054 | 0.040 | 4.887 (40,000) | 3.504 (8,107) |
| 10,000 | S00001 | 0.083 | 0.035 | 5.025 (40,000) | 0.033 (4) |
| 50,000 | L001 | 0.039 | 0.038 | 26.751 (200,000) | 17.720 (40,044) |
| 50,000 | S00001 | 0.045 | 0.035 | 26.867 (200,000) | 0.033 (4) |

- P01 (single-record lookup): ~0.03–0.08 ms in both setups; the differences are tiny and change sign, so no clear RLS overhead is measurable for P01 at this precision.
- P02 is not a like-for-like speed comparison: Setup A returns every record (the wrong result), Setup B only the permitted ones.
- Team `analyse.py`: full coverage (every planned case present), no errors.
- Screenshots: 27_perf_1000_v2.png, 28_perf_10000_v2.png, 29_perf_50000_v2.png

## Team analysis
- Team `analyse.py` run on all results (PostgreSQL v2 + MongoDB): created
  coverage, latency, matched-overhead, pilot-validation, errors and 4 graphs
  in `results/comparison` (screenshot 30_analysis_outputs.png).

## Caveats
- PostgreSQL and MongoDB ran on different machines/setups unless the team confirms otherwise, so absolute PostgreSQL-vs-MongoDB speed should not be compared directly.
- MongoDB Setup D S00001 P02 at 50k (~1.2 s for 4 records) may have a similar index cause; not checked (could be verified with explain()).
