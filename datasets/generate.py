"""Rebuild all shared synthetic datasets with Python 3.9 or newer."""
import csv
import hashlib
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HEADERS = {
    "students": ["student_id", "student_name"],
    "courses": ["course_id", "course_name"],
    "lecturers": ["lecturer_id", "lecturer_name"],
    "teaching_assignments": ["lecturer_id", "course_id"],
    "academic_records": ["record_id", "student_id", "course_id", "grade"],
}

def write(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)

def dataset(size):
    pilot = size == "pilot"
    count = 3 if pilot else int(size)
    students = [(f"S{i:05}", f"Student {i}") for i in range(1, count+1)]
    courses = [(f"C{i:03}", f"Course {i}") for i in range(1, 4 if pilot else 21)]
    lecturers = [(f"L{i:03}", f"Lecturer {i}") for i in range(1, 3 if pilot else 6)]
    assignments = [(lecturers[i % len(lecturers)][0], s[0]) for i,s in enumerate(courses)]
    records = [(1,"S00001","C001","A"),(2,"S00002","C002","B"),
               (3,"S00001","C003","C"),(4,"S00003","C001","B")]
    if pilot:
        assignments = [("L001","C001"),("L002","C002"),("L002","C003")]
    else:
        records = []
        rng = random.Random(42)
        for index,(student,_) in enumerate(students):
            for course,_ in (courses[:4] if index == 0 else rng.sample(courses,4)):
                records.append((len(records)+1,student,course,rng.choice("ABCDF")))
    course_ids = {course for course,_ in courses}
    student_ids = {s for s,_ in students}
    lecturer_ids = {s for s,_ in lecturers}
    assert len(records) == (4 if pilot else count*4)
    assert len(records) == len({i for i,*_ in records}) == len({(s,t) for _,s,t,_ in records})
    assert all(s in student_ids and t in course_ids and g in set("ABCDF") for _,s,t,g in records)
    assert len(assignments)==len(set(assignments)) and all(l in lecturer_ids and t in course_ids for l,t in assignments)
    return dict(zip(HEADERS,[students,courses,lecturers,assignments,records]))

if __name__ == "__main__":
    manifest = []
    for size in ["pilot","1000","10000","50000"]:
        for name, data in dataset(size).items():
            path = ROOT / size / (name+".csv")
            write(path, HEADERS[name], data)
            manifest.append([size,name,len(data),hashlib.sha256(path.read_bytes()).hexdigest()])
    write(ROOT/"manifest.csv",["dataset","file","rows","sha256"],manifest)
    print("Verified all four datasets.")
