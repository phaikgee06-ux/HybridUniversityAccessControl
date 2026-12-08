// Create indexes for the academic_records collection.

{
    const universityDB = db.getSiblingDB("university_db");
    const records = universityDB.getCollection("academic_records");

    // Unique academic record identifier
    records.createIndex({ record_id: 1 }, { unique: true });

    // One academic record per student-course combination
    records.createIndex(
        { student_id: 1, course_id: 1 },
        { unique: true }
    );

    // Support student-based queries
    records.createIndex({ student_id: 1 });

    // Support course-based queries
    records.createIndex({ course_id: 1 });

    print("Index setup completed.");
    printjson(records.getIndexes());
}
