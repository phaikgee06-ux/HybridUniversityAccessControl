# HybridUniversityAccessControl

A comparative study of Role-Based Access Control (RBAC) and hybrid record-level access control in PostgreSQL and MongoDB for university academic records.

## 1. Project Overview

This project is conducted as part of the SEG2102 Database Final Assessment.

The study investigates the effectiveness of combining role-based access control with record-level access restrictions in university database systems.

PostgreSQL implements hybrid access control through native Row-Level Security (RLS), while MongoDB implements hybrid access control through role-aware views.

The study evaluates:

- Access control correctness
- Query performance
- Performance overhead
- Scalability
- Access control granularity
- Implementation complexity
- Experimental reproducibility

## 2. Experimental Configurations

Four experimental configurations are evaluated.

| Setup | Database | Access Control Model |
|-------|----------|----------------------|
| A | PostgreSQL | RBAC only |
| B | PostgreSQL | Hybrid RBAC and Row-Level Security |
| C | MongoDB | RBAC only |
| D | MongoDB | Hybrid RBAC and role-aware views |

Setups A and C represent the baseline configurations.

Setups B and D represent the proposed hybrid configurations.

## 3. Repository Structure

| Directory / File | Description |
|------------------|-------------|
| `postgresql/` | PostgreSQL implementation and execution scripts |
| `mongodb/` | MongoDB implementation and dataset loading scripts |
| `datasets/` | Synthetic datasets, generation script and dataset manifest |
| `benchmarks/` | Common benchmarking framework and pilot test cases |
| `results/raw/` | Raw experimental observations |
| `results/postgresql/` | PostgreSQL experimental results |
| `results/mongodb/` | MongoDB experimental results |
| `results/mongodb-summary/` | MongoDB comparative analysis outputs |
| `results/final-summary/` | Combined PostgreSQL and MongoDB analysis outputs |
| `visualisations/` | Analysis and graph generation scripts |
| `evidence/` | Experimental screenshots and supporting evidence |
| `docs/` | Experimental environment documentation |
| `README.md` | Project overview and reproduction instructions |

## 4. Software Requirements

The following software is required to reproduce the complete experimental workflow:

- Git
- Python 3
- PostgreSQL
- psql
- MongoDB
- mongosh
- uv

The following Python packages are required:

- psycopg
- pymongo
- pandas
- matplotlib

Install the required Python packages:

```bash
python -m pip install "psycopg[binary]" pymongo pandas matplotlib
```

For comparative analysis using the existing raw results, only pandas and matplotlib are required:

```bash
python -m pip install pandas matplotlib
```

All subsequent commands should be executed from the repository root unless otherwise specified.

## 5. Dataset Generation and Preparation

Both database implementations use identical synthetic datasets to maintain consistency across the experimental configurations.

### 5.1 Dataset Sizes

| Dataset | Number of Students | Academic Records |
|---------|--------------------|------------------|
| Pilot | 3 | 4 |
| 1000 | 1,000 | 4,000 |
| 10000 | 10,000 | 40,000 |
| 50000 | 50,000 | 200,000 |

### 5.2 Dataset Structure

Each dataset contains five CSV files:

- `students.csv`
- `lecturers.csv`
- `courses.csv`
- `teaching_assignments.csv`
- `academic_records.csv`

The datasets represent university academic records and their relationships with students, lecturers, courses and teaching assignments.

### 5.3 Dataset Generation

Execute:

```bash
python datasets/generate.py
```

A fixed random seed of 42 is used for the larger synthetic datasets to support reproducibility.

### 5.4 Dataset Validation

The dataset generation script validates:

- Academic record counts
- Unique record identifiers
- Unique student-course combinations
- Valid student references
- Valid course references
- Valid teaching assignments
- Valid academic grades

Expected output:

```text
Verified all four datasets.
```

The dataset manifest is stored in:

```text
datasets/manifest.csv
```

The manifest records dataset row counts and SHA-256 checksums.

During final experimental validation, all four datasets were successfully regenerated in a separate temporary directory, and the regenerated manifest matched the committed manifest.

## 6. PostgreSQL Implementation

PostgreSQL implements two experimental configurations:

- Setup A: RBAC only
- Setup B: Hybrid RBAC and Row-Level Security

Detailed implementation and execution instructions are available in:

[PostgreSQL Execution Guide](postgresql/README.md)

### 6.1 Implementation Files

| File | Description |
|------|-------------|
| `01_schema.sql` | Database schema creation |
| `02_rbac.sql` | Role-based access control configuration |
| `03_rls_policies.sql` | Row-Level Security policies |
| `load_dataset.py` | Dataset loading |
| `switch_to_a.sql` | Switch to baseline configuration |
| `switch_to_b.sql` | Switch to hybrid configuration |
| `pilot_reassign.sql` | Pilot teaching assignment reassignment |
| `pilot_restore.sql` | Restore original teaching assignments |
| `upgrade_policies_v2.sql` | Optimised RLS policies |
| `run_pg_batch.py` | PostgreSQL benchmark execution |

### 6.2 Pilot Benchmark

After completing the database setup and configuring the required test identities, execute:

```bash
uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase pilot
```

### 6.3 Performance Benchmarks

Execute:

```bash
uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase perf --size 1000
```

```bash
uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase perf --size 10000
```

```bash
uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase perf --size 50000
```

Both PostgreSQL configurations query:

```text
public.academic_records
```

### 6.4 PostgreSQL Policy Optimisation

The initial PostgreSQL RLS policy implementation introduced a collation-related limitation affecting index utilisation.

The revised version 2 policies addressed this limitation through a compatible collation expression.

The main comparative experiments use the optimised version 2 policies.

Earlier version 1 experimental results are retained separately in:

```text
results/postgresql/policy_v1/
```

These results support supplementary policy ablation analysis and are excluded from the main comparative results.

## 7. MongoDB Implementation

MongoDB implements two experimental configurations:

- Setup C: RBAC only
- Setup D: Hybrid RBAC and role-aware views

Detailed implementation and execution instructions are available in:

[MongoDB Execution Guide](mongodb/README.md)

### 7.1 Implementation Files

| File | Description |
|------|-------------|
| `01_collections.js` | Collection creation |
| `02_indexes.js` | Index creation |
| `03_rbac.js` | Baseline RBAC configuration |
| `04_hybrid.js` | Hybrid access control implementation |
| `05_queries.js` | Query definitions |
| `06_switch_to_c.js` | Switch to baseline configuration |
| `07_load_dataset.py` | Dataset loading and validation |

### 7.2 Access Control Mechanism

Setup C provides access to the authorised collection through role-based permissions.

Setup D uses role-aware views to restrict the academic records returned to authenticated users.

The hybrid configuration evaluates the authenticated user's roles and applies the corresponding record-level restrictions.

### 7.3 Benchmark Execution

Start the common interactive benchmark launcher:

```bash
python benchmarks/session.py
```

Before executing a benchmark, ensure that the following are correctly configured:

- Loaded dataset
- Access control configuration
- Teaching assignment state
- Authenticated test identity
- Database name
- Collection or view

Refer to the MongoDB execution guide for detailed setup, authentication, dataset loading and configuration switching instructions.

## 8. Common Benchmarking Framework

Both database implementations use the shared benchmarking framework.

```text
benchmarks/run.py
benchmarks/session.py
```

Start the interactive benchmark launcher:

```bash
python benchmarks/session.py
```

The launcher requests:

- Database engine
- Access control model
- Dataset size
- Teaching assignment state
- Authenticated test identity
- Database table, collection or view
- MongoDB database name, where applicable
- Database connection string

Connection strings are entered through a hidden password prompt.

The benchmark script does not modify database contents or access control privileges.

### 8.1 Pilot Testing

The pilot test cases are defined in:

```text
benchmarks/pilot-cases.csv
```

Twelve pilot test cases are executed for each experimental configuration.

The pilot evaluates:

- Administrator access
- Student access to authorised academic records
- Lecturer access to assigned courses
- Unauthorised record retrieval
- Dynamic teaching assignment reassignment
- Preservation of student access permissions

Each pilot case is executed once per configuration.

### 8.2 Performance Testing

Two query workloads are evaluated.

| Workload | Description |
|----------|-------------|
| P01 | Single academic record lookup |
| P02 | List accessible academic record identifiers |

The performance test identities are:

| Identity | User Role |
|----------|-----------|
| S00001 | Student |
| L001 | Lecturer |

For each performance condition:

- Five warm-up executions are performed.
- Thirty measured executions are recorded.
- Warm-up executions are excluded from the recorded results.

### 8.3 Evaluation Metrics

The benchmarking framework records:

- Query latency
- Returned record count
- Unexpected records
- Missing records
- Duplicate records
- Access control outcomes

The comparative analysis calculates:

- Mean query latency
- Median query latency
- 95th percentile query latency
- Mean returned record count
- Access control mismatches
- Matched P01 performance overhead

Raw experimental observations are stored in:

```text
results/raw/
```

Do not append duplicate reproduction batches to the original submitted raw results.

## 9. Experimental Coverage

The completed experimental design contains 1,488 measured observations.

| Experimental Category | Planned | Recorded |
|-----------------------|--------:|---------:|
| Pilot testing | 48 | 48 |
| 1,000-student performance testing | 480 | 480 |
| 10,000-student performance testing | 480 | 480 |
| 50,000-student performance testing | 480 | 480 |
| Total | 1,488 | 1,488 |

### 9.1 Coverage by Configuration

| Setup | Pilot | Performance | Total |
|-------|------:|------------:|------:|
| A | 12 | 360 | 372 |
| B | 12 | 360 | 372 |
| C | 12 | 360 | 372 |
| D | 12 | 360 | 372 |
| Total | 48 | 1,440 | 1,488 |

All planned experimental observations were accounted for.

The observation counts exclude warm-up executions and supplementary PostgreSQL policy ablation experiments.

The final coverage results are available in:

[Experimental Coverage](results/final-summary/coverage.csv)

## 10. Comparative Analysis

The comparative analysis can be reproduced using the existing raw experimental observations without connecting to PostgreSQL or MongoDB.

The final analysis script is:

```text
visualisations/member3_summary.py
```

### 10.1 MongoDB Comparative Analysis

Execute:

```bash
python visualisations/member3_summary.py mongo
```

Generated outputs are stored in:

```text
results/mongodb-summary/
```

### 10.2 Combined Comparative Analysis

Execute:

```bash
python visualisations/member3_summary.py both
```

Generated outputs are stored in:

```text
results/final-summary/
```

### 10.3 Analysis Validation

The analysis script validates:

- Planned experimental coverage
- Observed experimental coverage
- Missing experimental observations
- Overlapping experimental observations
- Execution errors

If missing observations, overlapping runs or execution errors are detected, the script stops and requests a review of the affected experimental batch.

### 10.4 Generated Analysis Outputs

Each summary directory contains eight output files.

| File | Description |
|------|-------------|
| `coverage.csv` | Planned and observed experimental coverage |
| `pilot.csv` | Pilot access control outcomes |
| `latency.csv` | Query latency and returned record summaries |
| `lookup-overhead.csv` | Matched P01 mean latency overhead |
| `L001-P01.png` | Lecturer single-record lookup performance |
| `L001-P02.png` | Lecturer list-query performance |
| `S00001-P01.png` | Student single-record lookup performance |
| `S00001-P02.png` | Student list-query performance |

The generated performance graphs use median query latency.

Matched P01 performance overhead is calculated using mean query latency.

## 11. Experimental Results

### 11.1 Access Control Correctness

The pilot results evaluate whether the returned academic records match the expected record-level access requirements.

| Setup | Matching Outcomes | Mismatching Outcomes | Matching Rate |
|-------|------------------:|---------------------:|--------------:|
| A | 2 | 10 | 16.67% |
| B | 12 | 0 | 100% |
| C | 2 | 10 | 16.67% |
| D | 12 | 0 | 100% |

Both hybrid configurations matched all twelve expected pilot outcomes.

The baseline mismatches demonstrate the limitations of RBAC-only configurations when evaluated against the specified record-level access requirements.

These results demonstrate access control correctness for the tested scenarios rather than complete database security.

Detailed results:

[Pilot Results](results/final-summary/pilot.csv)

### 11.2 Performance Overhead

Performance overhead is calculated for matched P01 workloads using:

```text
Overhead (%) = ((Hybrid Mean Latency - Baseline Mean Latency)
                / Baseline Mean Latency) * 100
```

| Dataset | Identity | PostgreSQL Overhead | MongoDB Overhead |
|---------|----------|--------------------:|-----------------:|
| 1000 | L001 | 71.803% | 90.696% |
| 1000 | S00001 | -25.024% | -24.894% |
| 10000 | L001 | -16.086% | 51.671% |
| 10000 | S00001 | -42.319% | 621.753% |
| 50000 | L001 | -4.402% | 525.323% |
| 50000 | S00001 | -25.000% | 27.644% |

Positive values indicate higher observed mean latency under the hybrid configuration.

Negative values indicate lower observed mean latency under the hybrid configuration.

Negative overhead should not be interpreted as conclusive evidence that hybrid access control inherently improves query performance.

Detailed results:

- [Latency Summary](results/final-summary/latency.csv)
- [Lookup Overhead](results/final-summary/lookup-overhead.csv)

### 11.3 Performance Visualisations

#### Lecturer Single-Record Lookup (P01)

![Lecturer P01](results/final-summary/L001-P01.png)

#### Lecturer Accessible Record List (P02)

![Lecturer P02](results/final-summary/L001-P02.png)

#### Student Single-Record Lookup (P01)

![Student P01](results/final-summary/S00001-P01.png)

#### Student Accessible Record List (P02)

![Student P02](results/final-summary/S00001-P02.png)

### 11.4 Interpretation of Performance Results

The PostgreSQL and MongoDB hybrid configurations exhibit different observed performance overhead across dataset sizes and user identities.

P02 latency must be interpreted alongside returned record counts because the baseline and hybrid configurations may return different numbers of records.

Differences in returned record counts prevent P02 latency differences from being attributed solely to the computational overhead of the access control mechanism.

## 12. Experimental Environment

The actual experimental environment information is documented in:

[Experimental Environment](docs/environment.csv)

| Component | PostgreSQL Environment | MongoDB Environment |
|-----------|------------------------|---------------------|
| Processor | AMD Ryzen 7 9700X | Intel Core i7-12650H |
| RAM | 32 GB | 16 GB |
| Operating System | Windows 11 Pro | Windows 11 Home |
| Database Version | PostgreSQL 17.12 | MongoDB 8.0.38 |
| Python Version | 3.10.22 | 3.12.4 |
| Database Driver | psycopg 3.3.10 | PyMongo 4.20.3 |
| Installation | Native Windows | Native Windows |
| Docker | Not used | Not used |

Additional information regarding indexes, execution order and configuration-specific details is recorded in the environment documentation.

## 13. Experimental Evidence

Experimental screenshots and supporting evidence are stored in:

```text
evidence/
```

The central evidence index is available in:

[Evidence Index](evidence/index.csv)

The evidence index records:

- Screenshot paths
- Capture timestamps and time zones
- Git revisions, where verified or identified as inferred
- Experimental configurations
- Dataset sizes
- Authenticated identities
- Test cases and workloads
- Associated raw or summary results
- Research report references
- Supporting notes

### 13.1 Final Comparative Evidence

Final comparative screenshots are stored in:

```text
evidence/comparison/final/
```

These screenshots document:

- Experimental coverage
- Query latency
- Performance overhead
- Comparative performance graphs
- PostgreSQL policy ablation
- MongoDB analysis execution
- Evidence index validation

During final evidence validation:

- 155 evidence index entries were checked.
- All referenced screenshot paths existed.
- No duplicate screenshot paths were identified.
- All 11 final comparative screenshots were present.

### 13.2 Base-Paper Reproduction

Supplementary base-paper reproduction evidence is stored in:

```text
evidence/base_paper_reproduction/
```

Supporting documentation:

[Base-Paper Reproduction Notes](evidence/base_paper_reproduction/reproduction_notes.md)

The base-paper reproduction experiments are supplementary and are not included in the 1,488 main experimental observations.

## 14. Final Experimental Validation

Final experimental validation was conducted to verify the completeness, consistency and reproducibility of the experimental results.

Dataset generation and comparative analysis were reproduced in separate temporary directories to preserve the original committed experimental outputs.

### 14.1 Validation Results

| Validation Procedure | Result |
|----------------------|--------|
| Synthetic dataset regeneration | Passed |
| Dataset manifest comparison | Matched |
| Planned experimental observations | 1,488 |
| Recorded experimental observations | 1,488 |
| Missing experimental observations | 0 |
| MongoDB comparative analysis reproduction | Passed |
| Combined comparative analysis reproduction | Passed |
| Regenerated CSV summary comparisons | 8/8 matched |
| Missing indexed screenshots | 0 |
| Duplicate indexed screenshot paths | 0 |
| Final comparative screenshots | 11/11 present |

### 14.2 Regenerated Summary Tables

The following regenerated CSV tables matched their corresponding committed tables.

| Directory | File | Result |
|-----------|------|--------|
| final-summary | coverage.csv | MATCH |
| final-summary | pilot.csv | MATCH |
| final-summary | latency.csv | MATCH |
| final-summary | lookup-overhead.csv | MATCH |
| mongodb-summary | coverage.csv | MATCH |
| mongodb-summary | pilot.csv | MATCH |
| mongodb-summary | latency.csv | MATCH |
| mongodb-summary | lookup-overhead.csv | MATCH |

These validation results demonstrate the reproducibility of the comparative analysis using the existing raw experimental observations.

They do not represent an independent rerun of the original database performance benchmarks.

## 15. Research Limitations

The following limitations should be considered when interpreting the experimental findings.

### 15.1 Different Experimental Environments

PostgreSQL and MongoDB were evaluated using different hardware and software environments.

Consequently, absolute cross-database latency comparisons are interpreted descriptively rather than as controlled measurements of inherent database engine performance.

Greater emphasis is placed on within-database comparisons between baseline and hybrid configurations.

### 15.2 Different Returned Record Counts

Baseline and hybrid list queries may return different numbers of academic records.

Therefore, P02 query latency must be interpreted alongside returned record counts and access control correctness.

### 15.3 Measurement Variability

Query latency may be influenced by system scheduling, caching, database execution behaviour and other environmental factors.

Negative performance overhead does not establish that hybrid access control inherently improves query performance.

### 15.4 Scope of Security Evaluation

The pilot experiments evaluate predefined access control scenarios involving university academic records.

Successful pilot outcomes demonstrate correctness within the tested scenarios but do not establish complete protection against all possible database security threats.

### 15.5 Synthetic Dataset Limitations

The experiments use synthetic university datasets rather than production university databases.

The findings may not fully represent the complexity, workload distribution and operational requirements of real-world university information systems.

## 16. Reproducibility Instructions

### 16.1 Complete Experimental Reproduction

1. Clone the repository.
2. Install the required software and Python packages.
3. Generate and validate the synthetic datasets.
4. Configure PostgreSQL according to its execution guide.
5. Configure MongoDB according to its execution guide.
6. Load the appropriate experimental dataset.
7. Configure the required access control model.
8. Authenticate using the required test identity.
9. Execute the pilot and performance benchmarks.
10. Verify experimental coverage.
11. Generate comparative analysis tables and graphs.
12. Review the experimental evidence.

Use a separate reproduction copy or preserve the original raw results before executing additional benchmark batches.

### 16.2 Reproduce Existing Comparative Results

To reproduce only the comparative analysis, PostgreSQL and MongoDB installations are not required.

Clone the repository:

```bash
git clone https://github.com/phaikgee06-ux/HybridUniversityAccessControl.git
```

Enter the repository:

```bash
cd HybridUniversityAccessControl
```

Install the analysis packages:

```bash
python -m pip install pandas matplotlib
```

Generate MongoDB summary results:

```bash
python visualisations/member3_summary.py mongo
```

Generate combined comparative results:

```bash
python visualisations/member3_summary.py both
```

Verify that the analysis accounts for:

```text
Pilot observations: 48
Performance observations: 1440
Total observations: 1488
```

Compare the regenerated CSV summary tables with the original committed results.

## 17. Project Status

The following experimental components have been completed:

- [x] Synthetic dataset generation
- [x] Dataset validation
- [x] PostgreSQL baseline implementation
- [x] PostgreSQL hybrid implementation
- [x] MongoDB baseline implementation
- [x] MongoDB hybrid implementation
- [x] Pilot access control testing
- [x] Performance benchmarking
- [x] PostgreSQL policy ablation analysis
- [x] MongoDB comparative analysis
- [x] Combined comparative analysis
- [x] Performance visualisations
- [x] Experimental coverage validation
- [x] Dataset reproducibility verification
- [x] Comparative analysis reproducibility verification
- [x] Experimental environment documentation
- [x] Final evidence index validation

The main experimental workflow and comparative analysis validation are complete.

## 18. Conclusion

This project demonstrates the application of hybrid role-based and record-level access control in PostgreSQL and MongoDB for university academic records.

Both hybrid configurations improved access control correctness within the evaluated pilot scenarios compared with their corresponding RBAC-only configurations.

The performance results demonstrate that the observed cost of record-level access control varies according to database implementation, dataset size, user identity and workload.

The completed experimental framework, raw observations, analysis scripts, supporting evidence and reproducibility validation provide a foundation for evaluating the effectiveness and limitations of the proposed hybrid access control model.

## 19. Licence

Refer to the [LICENSE](LICENSE) file for licensing information.