"""Validate a repository dataset and optionally replace university_db's data."""
import argparse
import csv
import hashlib
from getpass import getpass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLLECTIONS = {
    "students": ("student_id", "student_name"),
    "lecturers": ("lecturer_id", "lecturer_name"),
    "courses": ("course_id", "course_name"),
    "teaching_assignments": ("lecturer_id", "course_id"),
    "academic_records": ("record_id", "student_id", "course_id", "grade"),
}


def read_dataset(size):
    with (ROOT / "datasets/manifest.csv").open(newline="", encoding="utf-8") as f:
        manifest = {r["file"]: r for r in csv.DictReader(f) if r["dataset"] == size}

    data = {}
    for name, fields in COLLECTIONS.items():
        path = ROOT / "datasets" / size / (name + ".csv")
        expected = manifest[name]
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected["sha256"]:
            raise ValueError(f"{name}: SHA-256 mismatch")

        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if tuple(reader.fieldnames or ()) != fields:
                raise ValueError(f"{name}: unexpected CSV headers")
            docs = list(reader)

        if len(docs) != int(expected["rows"]):
            raise ValueError(f"{name}: unexpected row count")
        if any(not v for d in docs for v in d.values()) or any(None in d for d in docs):
            raise ValueError(f"{name}: invalid or missing field")

        if name == "academic_records":
            for doc in docs:
                doc["record_id"] = int(doc["record_id"])

        data[name] = docs
        print(f"{name}: {len(docs):,} rows | SHA-256 OK")

    def unique(name, *fields):
        keys = {tuple(d[f] for f in fields) for d in data[name]}
        if len(keys) != len(data[name]):
            raise ValueError(f"{name}: duplicate key {fields}")
        return {k[0] for k in keys} if len(fields) == 1 else keys

    students = unique("students", "student_id")
    lecturers = unique("lecturers", "lecturer_id")
    courses = unique("courses", "course_id")
    unique("teaching_assignments", "lecturer_id", "course_id")
    unique("academic_records", "record_id")
    unique("academic_records", "student_id", "course_id")

    for d in data["teaching_assignments"]:
        if d["lecturer_id"] not in lecturers or d["course_id"] not in courses:
            raise ValueError("Invalid teaching assignment")
    for d in data["academic_records"]:
        if d["student_id"] not in students or d["course_id"] not in courses:
            raise ValueError("Invalid academic record")

    print("Data integrity checks passed.")
    return data


def main():
    parser = argparse.ArgumentParser()
    sizes = ["pilot", "1000", "10000", "50000"]
    parser.add_argument("--size", choices=sizes, required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--from-size", choices=sizes)
    args = parser.parse_args()

    print(f"Validating dataset: {args.size}")
    data = read_dataset(args.size)
    if not args.apply:
        print("DRY RUN COMPLETE. No MongoDB data changed.")
        return

    if not args.from_size:
        parser.error("--apply requires --from-size for current dataset verification.")

    from pymongo import MongoClient

    print(f"Validating current dataset: {args.from_size}")
    previous = read_dataset(args.from_size)
    uri = getpass("Paste setup administrator MongoDB URI (hidden): ")
    with MongoClient(uri, serverSelectionTimeoutMS=5000) as client:
        db = client["university_db"]
        client.admin.command("ping")
        existing = set(db.list_collection_names())
        if not set(COLLECTIONS).issubset(existing):
            raise RuntimeError("Required collections missing; no data changed.")
        for name, docs in previous.items():
            actual = {tuple(d.get(f) for f in COLLECTIONS[name])
                      for d in db[name].find({}, {"_id": 0})}
            expected = {tuple(d[f] for f in COLLECTIONS[name]) for d in docs}
            if db[name].count_documents({}) != len(docs) or actual != expected:
                raise RuntimeError(f"{name}: current dataset differs from {args.from_size}; no data changed.")

        confirmation = f"REPLACE university_db {args.from_size} WITH {args.size}"
        if input(f"Type {confirmation} to replace documents: ") != confirmation:
            print("Cancelled. No data changed.")
            return

        # Keep the collections, indexes, views, roles and users intact.
        for name, docs in data.items():
            db[name].delete_many({})
            db[name].insert_many(docs)
            n = db[name].count_documents({})
            if n != len(docs):
                raise RuntimeError(f"{name}: post-load count mismatch")
            print(f"{name}: {n:,} documents loaded")

        print("Dataset loading completed. Verify indexes, roles and views separately.")


if __name__ == "__main__":
    main()
