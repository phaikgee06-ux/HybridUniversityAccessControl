
# HybridUniversityAccessControl

A comparative study of RBAC and hybrid record-level access control in PostgreSQL and MongoDB for university academic records.

## 1. Project Overview

This project is conducted as part of the SEG2102 Database Final Assessment. It compares role-based access control (RBAC) and hybrid record-level access control in PostgreSQL and MongoDB using university academic records.

The study evaluates access control correctness, query performance, scalability, access control granularity and implementation complexity.

## 2. Experimental Configurations

| Setup | Database | Access Control Model |
|---|---|---|
| A | PostgreSQL | RBAC only |
| B | PostgreSQL | Hybrid RBAC and row-level security |
| C | MongoDB | RBAC only |
| D | MongoDB | Hybrid RBAC and role-aware views |

## 3. Repository Structure

| Directory | Description |
|---|---|
| postgresql/ | PostgreSQL implementation and benchmark execution scripts |
| mongodb/ | MongoDB implementation and dataset loading scripts |
| datasets/ | Synthetic experimental datasets and generation script |
| benchmarks/ | Common benchmark scripts and pilot test cases |
| results/ | Raw experimental observations and processed results |
| visualisations/ | Comparative analysis and graph generation scripts |
| evidence/ | Experimental screenshots and supporting evidence |
| docs/ | Project documentation and experimental environment information |

## 4. Prerequisites

The following software and Python packages are required:

- Git
- Python 3
- PostgreSQL and psql for Setups A and B
- MongoDB and mongosh for Setups C and D
- uv for the documented PostgreSQL batch execution commands
- psycopg with binary support
- pymongo
- pandas
- matplotlib

Install the required Python packages:

```bash
python -m pip install "psycopg[binary]" pymongo pandas matplotlib
```

The actual benchmark environment details are documented in `docs/environment.csv`.

All subsequent commands should be executed from the repository root unless otherwise specified.

## 5. Dataset Generation and Validation

The project uses shared synthetic datasets to maintain consistent data across PostgreSQL and MongoDB.

| Dataset | Students | Academic Records |
|---|---:|---:|
| Pilot | 3 | 4 |
| 1000 | 1,000 | 4,000 |
| 10000 | 10,000 | 40,000 |
| 50000 | 50,000 | 200,000 |

Each dataset contains five CSV files:

- students.csv
- lecturers.csv
- courses.csv
- teaching_assignments.csv
- academic_records.csv

Generate the datasets:

```bash
python datasets/generate.py
```

The generator uses a fixed random seed of 42 for the larger datasets and validates:

- Academic record counts
- Unique record identifiers
- Unique student-course combinations
- Valid student and course references
- Valid grades
- Valid teaching assignments

Expected output:

```text
Verified all four datasets.
```

The generated `datasets/manifest.csv` records the row counts and SHA-256 checksums of the dataset files.

Compare the regenerated manifest with the original committed manifest to verify dataset consistency.

## 6. PostgreSQL Implementation

PostgreSQL implements two experimental configurations:

- Setup A: RBAC only
- Setup B: RBAC with row-level security

Detailed database setup, user configuration and implementation instructions are available in [postgresql/README.md](postgresql/README.md).

After completing the database setup and configuring the test identities, execute the pilot benchmark:

```bash
uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase pilot
```

Execute the performance benchmarks:

```bash
uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase perf --size 1000
uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase perf --size 10000
uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase perf --size 50000
```

Both configurations query `public.academic_records`.

The main PostgreSQL results use the index-friendly version 2 row-level security policies.

The earlier version 1 policy results are retained separately in:

```text
results/postgresql/policy_v1/
```

These results are used for policy ablation analysis and are excluded from the main comparative results.

## 7. MongoDB Implementation

MongoDB implements two experimental configurations:

- Setup C: RBAC only
- Setup D: RBAC with role-aware views

The implementation files are located in `mongodb/`.

| File | Purpose |
|---|---|
| 01_collections.js | Collection creation |
| 02_indexes.js | Index creation |
| 03_rbac.js | Baseline role-based access control |
| 04_hybrid.js | Hybrid access control implementation |
| 05_queries.js | Query definitions |
| 06_switch_to_c.js | Switch to baseline Setup C |
| 07_load_dataset.py | Dataset loading and validation |

The common interactive benchmark launcher is available at:

```bash
python benchmarks/session.py
```

Before executing a benchmark, ensure that the correct dataset, access control configuration, assignment state and authenticated test identity are configured.

Select the appropriate MongoDB collection or view according to the experimental configuration.

Detailed MongoDB setup, dataset loading, authentication and configuration-switching instructions are pending confirmation from the MongoDB implementation member.

## 8. Common Benchmarking Framework

Both database implementations use the shared benchmarking framework in `benchmarks/run.py`.

The interactive launcher can be started using:

```bash
python benchmarks/session.py
```

The launcher requests:

- Database engine
- Access control model
- Loaded dataset
- Assignment state for pilot testing
- Authenticated test identity
- Database table, collection or view
- Database name for MongoDB
- Connection string

Connection strings are entered through a hidden password prompt rather than directly in the command history.

The benchmark script does not modify database contents or privileges.

### 8.1 Pilot Testing

The pilot test cases are defined in:

```text
benchmarks/pilot-cases.csv
```

The pilot evaluates access control correctness under original and reassigned teaching assignments.

Each pilot case is executed once per configuration.

### 8.2 Performance Testing

The performance experiments use two workloads:

| Workload | Description |
|---|---|
| P01 | Single academic record lookup |
| P02 | List accessible academic record identifiers |

The performance test identities are:

- S00001 (student)
- L001 (lecturer)

For each performance condition:

- Five warm-up executions are performed.
- Thirty measured executions are recorded.
- Warm-up executions are excluded from the recorded results.

The benchmark records query latency, returned record count, unexpected records, missing records, duplicate records and access control outcomes.

Raw benchmark observations are saved in:

```text
results/raw/
```

Do not append duplicate experimental batches to this directory. Preserve the original submitted results before conducting any reproduction runs.

## 9. Comparative Analysis

The comparative analysis can be reproduced using the existing raw experimental observations without connecting to PostgreSQL or MongoDB.

Install the analysis packages if necessary:

```bash
python -m pip install pandas matplotlib
```

### 9.1 MongoDB Analysis

```bash
python visualisations/member3_summary.py mongo
```

Output directory:

```text
results/mongodb-summary/
```

### 9.2 Combined PostgreSQL and MongoDB Analysis

```bash
python visualisations/member3_summary.py both
```

Output directory:

```text
results/final-summary/
```

The analysis script validates:

- Planned and observed experimental coverage
- Duplicate experimental observations
- Execution errors

The complete experimental design contains:

| Category | Observations |
|---|---:|
| Pilot observations | 48 |
| Performance observations | 1,440 |
| Total observations | 1,488 |

These counts exclude warm-up executions and supplementary policy ablation experiments.

If missing observations, overlapping runs or execution errors are detected, the script stops and requests a review of the affected batch.

### 9.3 Generated Results

| File | Description |
|---|---|
| coverage.csv | Planned and observed experimental coverage |
| pilot.csv | Pilot access control outcomes |
| latency.csv | Mean, median and 95th percentile latency, returned record counts and mismatches |
| lookup-overhead.csv | Mean latency overhead for matched P01 queries |
| L001-P01.png | Lecturer single-record lookup performance |
| L001-P02.png | Lecturer list-query performance |
| S00001-P01.png | Student single-record lookup performance |
| S00001-P02.png | Student list-query performance |

The generated performance graphs use median query latency.

The P01 overhead calculation uses mean latency for matched baseline and hybrid queries.

## 10. Experimental Evidence

Experimental screenshots and supporting evidence are stored in:

```text
evidence/
```

The evidence index is located at:

```text
evidence/index.csv
```

The index documents screenshot paths, capture timestamps, Git revisions, experimental configurations, workloads, associated result files and report references where available.

Final comparative evidence is stored in:

```text
evidence/comparison/final/
```

Base-paper reproduction notes are available in:

```text
evidence/base_paper_reproduction/reproduction_notes.md
```

## 11. Experimental Environment and Limitations

The experimental environment information is recorded in:

```text
docs/environment.csv
```

Hardware specifications, operating systems, database versions, Python versions, driver versions, resource allocations, indexes and execution order should be recorded for the actual benchmark environments.

Where experimental environments differ, absolute cross-database latency should be interpreted descriptively rather than as a controlled comparison of inherent database engine performance.

Baseline and hybrid list queries may return different numbers of records because the hybrid configurations enforce record-level access restrictions. Therefore, P02 latency should be interpreted alongside returned record counts and access control correctness.

Pilot outcomes demonstrate correctness for the tested access control scenarios rather than proving complete database security.

## 12. Reproducibility

To reproduce the experimental workflow:

1. Install the required software and Python dependencies.
2. Generate and validate the shared datasets.
3. Configure PostgreSQL and MongoDB according to their implementation instructions.
4. Load the appropriate experimental dataset.
5. Configure the required access control model and authenticated test identity.
6. Execute the pilot and performance benchmarks.
7. Verify the completeness of the raw observations.
8. Generate the comparative analysis tables and graphs.
9. Review the experimental evidence and environment documentation.

To reproduce only the comparative analysis using existing results, execute:

```bash
python visualisations/member3_summary.py both
```
