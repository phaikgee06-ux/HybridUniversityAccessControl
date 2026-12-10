
const universityDB = db.getSiblingDB("university_db");

const collections = [
    "students",
    "lecturers",
    "courses",
    "academic_records",
    "teaching_assignments"
];

for (const collection of collections) {
    if (!universityDB.getCollectionNames().includes(collection)) {
        universityDB.createCollection(collection);
        print("Created collection: " + collection);
    } else {
        print("Collection already exists: " + collection);
    }
}

print("Collection setup completed.");
