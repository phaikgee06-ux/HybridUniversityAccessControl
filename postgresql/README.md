# PostgreSQL – Setup A (RBAC only) and Setup B (RBAC + Row-Level Security)

All commands are run from the repository root. PostgreSQL main instance, port 5432.

## One-time setup (as `postgres`)
```
psql -h localhost -p 5432 -U postgres -c "CREATE DATABASE university_db;"
psql -h localhost -p 5432 -U postgres -d university_db -f postgresql/01_schema.sql
psql -h localhost -p 5432 -U postgres -d university_db -f postgresql/02_rbac.sql
psql -h localhost -p 5432 -U postgres -d university_db -f postgresql/03_rls_policies.sql
```
Then set the test users' passwords inside `psql -h localhost -U postgres -d university_db`:
`\password uni_admin`, `\password "L001"`, `\password "L002"`, `\password "S00001"`, `\password "S00002"`.

| File | Purpose | MongoDB counterpart |
|---|---|---|
| `01_schema.sql` | 5 tables from the shared CSV columns; same indexes on `academic_records` | `01_collections.js`, `02_indexes.js` |
| `02_rbac.sql` | `admin_role`, `lecturer_role`, `student_role`; users `uni_admin`, `L001`, `L002`, `S00001`, `S00002` | `03_rbac.js` |
| `03_rls_policies.sql` | Row-level policies (inactive until Setup B) | `04_hybrid.js` |
| `upgrade_policies_v2.sql` | Only for databases created with the first (v1) policies: switches them to the index-friendly v2 conditions | – |
| `switch_to_a.sql` / `switch_to_b.sql` | RLS off (Setup A) / on (Setup B) | `06_switch_to_c.js` / `04_hybrid.js` |
| `pilot_reassign.sql` / `pilot_restore.sql` | Pilot teaching-assignment states for T08–T12 | – |
| `load_dataset.py` | Loads a dataset using the **same validation** as `07_load_dataset.py` | `07_load_dataset.py` |
| `run_pg_batch.py` | Runs `benchmarks/run.py` for every PostgreSQL case; logs each raw file in `results/postgresql/run_log.csv` | `benchmarks/session.py` (manual) |

## Benchmark runs
```
uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase pilot
uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase perf --size 1000
uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase perf --size 10000
uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase perf --size 50000
```
Both setups query the same object, `public.academic_records`. Measurement is done only by
`benchmarks/run.py` (5 warm-up + 30 measured runs for P01/P02; 1 run per pilot case).

## Notes for the report
- Policy v1 compared `current_user` (type `name`, collation "C") directly with the VARCHAR columns. Results were correct, but the student_id index could not be used (EXPLAIN: sequential scan of all records). Policy v2 casts it to text with the default collation, and the index is used. The v1 runs are kept in `results/postgresql/policy_v1/` and are not part of the main results.
- `record_id` is `INTEGER` (IDs come from the shared CSVs), not `SERIAL`.
- PostgreSQL also has primary keys/foreign keys on the other tables (MongoDB has none); `teaching_assignments` has a primary key on (lecturer_id, course_id).
- The lecturer policy reads `teaching_assignments` at query time, so a reassignment needs no role changes (MongoDB Setup D updates label roles instead).
- `postgres` (superuser, table owner) bypasses RLS; it is used only for setup and loading, never for measured runs.
