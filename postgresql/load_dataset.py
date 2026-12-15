"""Load a repository dataset into PostgreSQL university_db (Setups A and B).

Validation is NOT re-implemented here: it reuses read_dataset() from
mongodb/07_load_dataset.py, so both DBMSs load exactly the same checked data
(SHA-256 against datasets/manifest.csv, headers, row counts, keys, references).

The load replaces all rows in one transaction (TRUNCATE + COPY), keeps the
tables, indexes, roles and policies, then checks that every table holds
exactly the CSV rows and runs ANALYZE so the planner has fresh statistics.

Usage (from the repository root):
    uv run --with "psycopg[binary]" python postgresql/load_dataset.py --size pilot
"""
import argparse
import importlib.util
from getpass import getpass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Parents before children, because of the foreign keys.
TABLES = {
    "students": ("student_id", "student_name"),
    "lecturers": ("lecturer_id", "lecturer_name"),
    "courses": ("course_id", "course_name"),
    "teaching_assignments": ("lecturer_id", "course_id"),
    "academic_records": ("record_id", "student_id", "course_id", "grade"),
}


def shared_read_dataset():
    spec = importlib.util.spec_from_file_location(
        "mongo_loader", ROOT / "mongodb" / "07_load_dataset.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.read_dataset


def load(conn, size):
    from psycopg import sql
    data = shared_read_dataset()(size)
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("TRUNCATE " + ", ".join(TABLES))
            for name, fields in TABLES.items():
                stmt = sql.SQL("COPY {} ({}) FROM STDIN").format(
                    sql.Identifier(name), sql.SQL(", ").join(map(sql.Identifier, fields)))
                with cur.copy(stmt) as copy:
                    for row in data[name]:
                        copy.write_row([row[f] for f in fields])
            for name, fields in TABLES.items():
                cur.execute(sql.SQL("SELECT {} FROM {}").format(
                    sql.SQL(", ").join(map(sql.Identifier, fields)), sql.Identifier(name)))
                actual = {tuple(str(v) for v in r) for r in cur.fetchall()}
                expected = {tuple(str(row[f]) for f in fields) for row in data[name]}
                if len(actual) != len(data[name]) or actual != expected:
                    raise RuntimeError(f"{name}: loaded rows differ from the CSV; load rolled back.")
                print(f"{name}: {len(actual):,} rows loaded and verified")
    conn.execute("ANALYZE")
    print(f"Dataset {size} loaded into university_db. ANALYZE done.")


def main():
    import psycopg
    from psycopg.conninfo import make_conninfo
    p = argparse.ArgumentParser()
    p.add_argument("--size", choices=["pilot", "1000", "10000", "50000"], required=True)
    p.add_argument("--port", default="5432")
    a = p.parse_args()
    pw = getpass("Password for the setup administrator 'postgres' (hidden): ")
    dsn = make_conninfo(host="localhost", port=a.port, dbname="university_db",
                        user="postgres", password=pw)
    with psycopg.connect(dsn, autocommit=True) as conn:
        load(conn, a.size)


if __name__ == "__main__":
    main()
