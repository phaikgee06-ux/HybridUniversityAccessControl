# MongoDB execution guide

Run these instructions from the repository root in **Windows Command Prompt (CMD)**. Blocks marked JavaScript run at the `university_db>` prompt in **mongosh**.

| Setup | Model in the launcher | Query target | Enforced access |
| --- | --- | --- | --- |
| C | `baseline` | `academic_records` | Collection-level RBAC. Students and lecturers can read the full collection. |
| D | `hybrid` | `academic_records_view` | The view checks `$$USER_ROLES` for the student's own ID, an assigned course or the administrator role. |

**Use an isolated test instance.** The scripts change users and roles. The dataset replacement command deletes and reloads five collections. Preserve existing results and back up any data you need before reproducing the experiment. To review the submitted results without changing the database, go to [Results and evidence](#7-results-and-evidence).

## 1. Prepare the environment

The recorded environment used MongoDB Server 8.0.38, mongosh 2.14.3, Python 3.12.4 and PyMongo 4.20.3 on Windows 11, without Docker. See [environment.csv](../docs/environment.csv) for the machine and indexes.

Use a running local MongoDB instance on port 27017 with authorisation enabled. The setup administrator must be able to manage collections, views, users and roles in `university_db`. The examples use an existing setup account named `admin` authenticated against `admin`. Substitute your setup account if it differs. Keep credentials out of files, screenshots and commits.

Open CMD at the repository root. For a new Python environment, run the first command once. Activate the environment each time you open a new CMD window.

```bat
python -m venv "%USERPROFILE%\hybrid-benchmark-venv"
call "%USERPROFILE%\hybrid-benchmark-venv\Scripts\activate.bat"
python -m pip install pymongo==4.20.3
python mongodb\07_load_dataset.py --size pilot
```

The last command validates the checked-in pilot files against [the manifest](../datasets/manifest.csv) without changing MongoDB. Expect `Data integrity checks passed.` and `DRY RUN COMPLETE.` Resolve any checksum or data error before loading. To regenerate the datasets in a separate clean copy, run `python datasets\generate.py` and compare the manifest with the committed version.

## 2. Initialise a fresh database

Skip initialisation if the five collections, indexes, test users and data already exist. Check the current dataset before replacing it.

**Window A — setup administrator.** From the repository root, connect and enter the password when prompted.

```bat
mongosh "mongodb://localhost:27017/university_db" --username admin --authenticationDatabase admin
```

Run in mongosh on the fresh instance.

```javascript
load("mongodb/01_collections.js")
load("mongodb/02_indexes.js")
db.academic_records.getIndexes()
load("mongodb/03_rbac.js")
```

Check for `_id_`, unique `record_id_1`, unique compound `student_id_1_course_id_1`, `student_id_1` and `course_id_1`. The RBAC script creates roles and prompts for five new passwords in order — `uni_admin`, `L001`, `L002`, `S00001`, `S00002`. Run it once. Use the switch scripts in section 3 for subsequent changes.

**Window B — initial pilot import.** The loader's `--apply` option verifies a previous dataset, so it cannot initialise empty collections. The following helper is provided here for a fresh installation. It reuses the repository's validation function and stops if any target collection is missing or contains data.

Open a second CMD at the repository root, activate the environment and create a temporary file outside the repository.

```bat
call "%USERPROFILE%\hybrid-benchmark-venv\Scripts\activate.bat"
notepad "%TEMP%\university_seed_pilot.py"
```

Save the following Python code in that file.

```python
from getpass import getpass
from runpy import run_path
from pymongo import MongoClient

data = run_path("mongodb/07_load_dataset.py")["read_dataset"]("pilot")
with MongoClient("localhost", 27017, username="admin",
                 password=getpass("Setup admin password: "), authSource="admin",
                 serverSelectionTimeoutMS=5000) as client:
    db = client["university_db"]
    if not set(data).issubset(db.list_collection_names()):
        raise SystemExit("Missing collection. Check 01_collections.js.")
    if any(db[name].count_documents({}) for name in data):
        raise SystemExit("Expected empty collections. No data changed.")
    for name, docs in data.items():
        db[name].insert_many(docs)
        print(name, db[name].count_documents({}))
```

Run the helper from the repository root in Window B.

```bat
python "%TEMP%\university_seed_pilot.py"
```

Expect 3 students, 2 lecturers, 3 courses, 3 teaching assignments and 4 academic records. Stop if these counts differ. Keep Window A open for administrative commands and Window B for Python.

## 3. Select a setup and check access

Use **one** of these commands in Window A for each change. For D, load the dataset first so the script can derive the course roles from the current teaching assignments.

| Action | Command in mongosh | Check |
| --- | --- | --- |
| Enable D or refresh its roles | `load("mongodb/04_hybrid.js")` | Students and lecturers have `hybrid_reader_role` plus their labels. The administrator has `admin_view`. |
| Restore C | `load("mongodb/06_switch_to_c.js")` | Lecturers have `lecturer_role`, students have `student_role` and `uni_admin` has `readWrite`. |

The benchmark launcher records the selected model. It does **not** switch roles or change teaching assignments. Start a fresh test connection after each change.

For a manual pilot check, open another CMD at the repository root and sign in as the student.

```bat
mongosh "mongodb://localhost:27017/university_db" --username S00001 --authenticationDatabase university_db
```

In mongosh, load the query definitions and call the function for the current setup.

```javascript
load("mongodb/05_queries.js")
```

| Sign in as | Setup C | Setup D | Original pilot IDs |
| --- | --- | --- | --- |
| S00001 | `setupC_Q1()` | `setupD_Q1()` | 1, 3 |
| L001 | `setupC_Q2()` | `setupD_Q2()` | 1, 4 |
| uni_admin | `setupC_Q3()` | `setupD_Q3()` | 1, 4 for C001 |

Reconnect with the corresponding username and load the file for each account. The C examples filter the query explicitly. To check the distinction as S00001, run `db.academic_records.find({}, {_id: 0, record_id: 1}).toArray()`. C returns all four pilot records. D should deny direct collection access while the view returns only IDs 1 and 3.

## 4. Run a benchmark session

In Window B, run this command **once per identity and assignment state**.

```bat
python benchmarks\session.py
```

Example for the original pilot under D with S00001, in prompt order.

| Prompt | Input |
| --- | --- |
| Database | `mongo` |
| Model | `hybrid` for D or `baseline` for C |
| Loaded dataset | `pilot`, `1000`, `10000` or `50000` |
| Assignment state (pilot only) | `original` or `reassigned` |
| Authenticated test identity | `S00001` |
| Collection or view | `academic_records_view` for D or `academic_records` for C |
| MongoDB database name | `university_db` |
| Hidden connection string | `mongodb://S00001:<encoded-password>@localhost:27017/university_db?authSource=university_db` |

Replace the placeholder locally with the URI-encoded password. Use the matching account for every session. For the launcher's `admin` identity use **uni_admin** in the URI, authenticated against `university_db`. Keep the setup administrator separate from all benchmark identities.

## 5. Pilot tests and lecturer reassignment

Use D then C as a reproduction sequence, following the documented completion order. The original execution timestamps were not independently verified. Complete the following cycle for each setup. See [pilot-cases.csv](../benchmarks/pilot-cases.csv) for expected IDs.

1. In Window A, verify the original assignments with `db.teaching_assignments.find({}, {_id: 0}).sort({course_id: 1}).toArray()`. L001 teaches C001. L002 teaches C002 and C003. Select the setup in section 3.
2. Run the four original sessions in Window B.
3. In Window A, swap C001 and C002 as shown below. Leave C003 with L002. Refresh roles for D.
4. Run the three reassigned sessions in Window B.
5. Restore the original assignments and verify them before changing setup or dataset.

| State | Separate launcher sessions and corresponding tests |
| --- | --- |
| `original` | `admin` T01 · `S00001` T02–T03 · `L001` T04–T06 · `L002` T07 |
| `reassigned` | `L001` T08–T10 · `L002` T11 · `S00001` T12 |

**Reassign on the pilot only.** Check that each update matches and modifies one document. If either count differs, stop and inspect the assignments.

```javascript
db.teaching_assignments.updateOne({lecturer_id:"L001",course_id:"C001"},{$set:{lecturer_id:"L002"}})
db.teaching_assignments.updateOne({lecturer_id:"L002",course_id:"C002"},{$set:{lecturer_id:"L001"}})
db.teaching_assignments.find({}, {_id:0}).sort({course_id:1}).toArray()
```

For D, run `load("mongodb/04_hybrid.js")` again before testing. For C, keep the baseline roles. With D, L001 should now see record 2, L002 should see records 1, 3 and 4, and S00001 should still see 1 and 3.

**Restore after T12.**

```javascript
db.teaching_assignments.updateOne({lecturer_id:"L002",course_id:"C001"},{$set:{lecturer_id:"L001"}})
db.teaching_assignments.updateOne({lecturer_id:"L001",course_id:"C002"},{$set:{lecturer_id:"L002"}})
db.teaching_assignments.find({}, {_id:0}).sort({course_id:1}).toArray()
```

Refresh D again if active. Verify the original assignments and inspect `db.getUser("L001").roles` and `db.getUser("L002").roles`. The switch script changes roles only. It does not restore data.

## 6. Performance benchmarks

Finish both setups at the current size before moving to the next row. Use the actual current dataset for `--from-size`. The loader checks it against the manifest before replacement. A mismatch can mean the pilot assignments were not restored.

| Current → target | Expected academic records |
| --- | ---: |
| pilot → 1000 | 4,000 |
| 1000 → 10000 | 40,000 |
| 10000 → 50000 | 200,000 |

For the first transition, run in Window B.

```bat
python mongodb\07_load_dataset.py --size 1000
python mongodb\07_load_dataset.py --size 1000 --from-size pilot --apply
```

Enter the setup administrator URI at the hidden prompt, for example `mongodb://admin:<encoded-password>@localhost:27017/?authSource=admin`. Review the target, then enter `REPLACE university_db pilot WITH 1000` only on the disposable benchmark database. Each collection is replaced separately. If interrupted, check all five collections before proceeding.

For each target size, repeat these steps.

1. Check `db.academic_records.countDocuments({})` and `db.academic_records.getIndexes()` in Window A.
2. Enable D with section 3 to refresh the course labels. Run section 4 separately for S00001 and L001 with the loaded size and the view.
3. Switch to C and repeat for both identities using the collection.
4. For the next transition, substitute the next target and current size in the commands above. Use the confirmation text shown by the loader.

For clarity, the second transition uses these commands after both 1,000-student setups are complete.

```bat
python mongodb\07_load_dataset.py --size 10000
python mongodb\07_load_dataset.py --size 10000 --from-size 1000 --apply
```

After completing both 10,000-student setups, use the final transition.

```bat
python mongodb\07_load_dataset.py --size 50000
python mongodb\07_load_dataset.py --size 50000 --from-size 10000 --apply
```

Each session runs P01 (lookup of record 1) and P02 (list). Each workload has five unrecorded warm-ups and 30 measured runs. Expect 60 timed rows per session and 240 per dataset size.

## 7. Results and evidence

Each successful session prints its new CSV path under [results/raw](../results/raw/). Preserve the submitted files. Reproduce in a separate working copy and keep the original raw CSVs outside that copy's analysis input directory to avoid duplicate observations.

For a complete MongoDB run, expect **24 pilot rows and 720 timed rows**. Check the `outcome`, `unexpected`, `missing` and `duplicates` columns. A baseline mismatch may reflect broader read permissions. Investigate every execution error and any hybrid mismatch. Compare P02 latency alongside returned record counts.

To analyse the existing results without connecting to MongoDB, run from the root using a working copy with one complete set of observations.

```bat
python -m pip install pandas matplotlib
python visualisations\member3_summary.py mongo
```
Screenshot capture times were estimated using the Windows creation timestamps of the original auto-saved screenshots. The code_commit field references the corresponding screenshot commit. The exact code revisions used during execution could not be independently verified.

Review [MongoDB summaries](../results/mongodb-summary/), [manual query evidence](../evidence/mongodb/), [benchmark screenshots](../evidence/benchmarks/mongodb/) and the [evidence index](../evidence/index.csv). Record the actual capture time, code revision and result path when collecting new evidence.
